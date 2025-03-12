import json
from enum import Enum

from json_utils import get_json_node
from log_file import LogFile
from log_entry import LogEntry
from time_range import TimeRange
from string_utils import find_after_text, extract_between, to_int


class RpcType(Enum):
    UNKNOWN = 0
    BRIDGE_REQ = 1
    BRIDGE_RESP = 2
    AS_REQ = 3
    AS_RESP = 4


class RpcTypeFilter:
    def __init__(self, type_filter: RpcType):
        # Allow everything and turn off options as needed
        self.allow_as = RpcType.AS_REQ
        self.allow_bridge = RpcType.BRIDGE_REQ

        if type_filter == RpcType.AS_REQ:
            self.allow_bridge = 0
        if type_filter == RpcType.BRIDGE_REQ:
            self.allow_as = 0

    def passes(self, rpc_type: RpcType | None):
        if rpc_type:
            if rpc_type == self.allow_as or rpc_type == self.allow_bridge:
                return True
        return False

    def log_item_passes(self, item: LogEntry):
        rpc_type = LogRpc.get_rpc_type(item)
        return self.passes(rpc_type)


class RpcResult(Enum):
    NO_RESPONSE = 0
    SUCCESS = 1
    FAIL = 2
    NO_SUCCESS_FIELD = 3
    TIMEOUT = 4
    JSON_PARSE_ERROR = 5

    def __str__(self):
        if self is RpcResult.SUCCESS:
            return "✅ Success"
        if self is RpcResult.FAIL:
            return "🚩 Success=False"
        if self is RpcResult.NO_SUCCESS_FIELD:
            return "❓ Success field missing"
        if self is RpcResult.TIMEOUT:
            return "🔥 Timeout"
        if self is RpcResult.NO_RESPONSE:
            return "⚠️ No response"
        if self is RpcResult.JSON_PARSE_ERROR:
            return "‼️ JSON parse error"

    def icon(self, succeed_quietly=False):
        if self is RpcResult.SUCCESS:
            if succeed_quietly:
                return "  "
            return "✅"
        if self is RpcResult.FAIL:
            return "🚩"
        if self is RpcResult.NO_SUCCESS_FIELD:
            return "❓"
        if self is RpcResult.TIMEOUT:
            return "🔥"
        if self is RpcResult.NO_RESPONSE:
            return "⚠️"
        if self is RpcResult.JSON_PARSE_ERROR:
            return "‼️"


class LogRpc:
    # Entries in the LogEntry.'items' dictionary. str unless otherwise noted.
    REQUEST = "rpc"
    RPC_TYPE = "rpc_type"  # Int: 1=Bridge req, 2=Bridge resp, 3=AS req, 4=AS resp
    REQUEST_ID = "rpc_id"  # Int
    RESPONSE = "rpc_resp"
    RESPONSE_ID = "rpc_resp_id"  # Int
    RESPONSE_PROCESSED = "rpc_resp_processed"  # Bool
    RESPONSE_RESULT = "rpc_resp_result"  # Bool or None
    LINKED_REQUEST = "rpc_request_item"  # LogEntry
    LINKED_RESPONSE = "rpc_response_item"  # LogEntry
    RESPONSE_TIMEOUT_ID = "rpc_timeout_id"  # Int
    RESPONSE_TIME = "rpc_timeout_id"  # Timespan
    RESULT_CODE = "rpc_result_code"  # RpcResult

    @staticmethod
    def is_request(item: LogEntry):
        return item.items.get(LogRpc.REQUEST) is not None

    @staticmethod
    def get_request(item: LogEntry):
        return item.items.get(LogRpc.REQUEST)

    @staticmethod
    def is_response(item: LogEntry):
        return item.items.get(LogRpc.RESPONSE) is not None

    @staticmethod
    def is_response_slow(item: LogEntry, threshold_ms=1000) -> bool | None:
        time_range: TimeRange = item.items.get(LogRpc.RESPONSE_TIME)
        if time_range is None:
            return None
        return time_range.longer_than_ms(threshold_ms)

    @staticmethod
    def get_response_timerange(item: LogEntry) -> TimeRange | None:
        return item.items.get(LogRpc.RESPONSE_TIME)

    @staticmethod
    def get_response(item: LogEntry):
        return item.items.get(LogRpc.RESPONSE)

    @staticmethod
    def get_result(item: LogEntry):
        return item.items.get(LogRpc.RESPONSE_RESULT)

    @staticmethod
    def get_result_code(item: LogEntry) -> RpcResult | None:
        return item.items.get(LogRpc.RESULT_CODE)

    @staticmethod
    def is_response_processed(item: LogEntry):
        return item.items.get(LogRpc.RESPONSE_PROCESSED) is not None

    @staticmethod
    def set_response_processed(item: LogEntry):
        item.items[LogRpc.RESPONSE_PROCESSED] = True

    @staticmethod
    def get_linked_response(item: LogEntry) -> LogEntry | None:
        return item.items.get(LogRpc.LINKED_RESPONSE)

    @staticmethod
    def request_matches_type_response(*, request: LogEntry, response: LogEntry):
        request_type = LogRpc.get_rpc_type(request)
        response_type = LogRpc.get_rpc_type(response)
        if request_type == RpcType.AS_REQ and response_type == RpcType.AS_RESP:
            return True
        if request_type == RpcType.BRIDGE_REQ and response_type == RpcType.BRIDGE_RESP:
            return True
        return False

    @staticmethod
    def request_matches_response(*, request: LogEntry, response: LogEntry):
        result = False
        type_match = LogRpc.request_matches_type_response(request=request, response=response)
        if type_match:
            request_id = request.items.get(LogRpc.REQUEST_ID)
            if request_id is not None and response.items.get(LogRpc.RESPONSE_ID) == request_id:
                result = True
        return result

    @staticmethod
    def set_rpc_type(item: LogEntry, rpc_type: RpcType):
        item.items[LogRpc.RPC_TYPE] = rpc_type

    @staticmethod
    def get_rpc_type(item: LogEntry) -> RpcType:
        rpc_type = item.items.get(LogRpc.RPC_TYPE)
        if rpc_type:
            return rpc_type
        return RpcType.UNKNOWN


def process_bridge(log: LogFile):
    for item in log.items:  # type: LogEntry
        result_code = item.items.get(LogRpc.RESULT_CODE)
        done = result_code is not None

        if not done:
            done = parse_request(item)
            if not done:
                done = parse_request_as(item)

                if not done:
                    done = parse_response(item)

                    if not done:
                        done = parse_response_as(item)

                        if not done:
                            done = parse_timeout(item)

    link_responses(log)


def parse_request(item: LogEntry):
    result = False
    rpc = find_after_text(item.raw, "Sending json-rpc request: ", 90, 20)
    if rpc is not None:
        result = True
        LogRpc.set_rpc_type(item, RpcType.BRIDGE_REQ)
        item.items[LogRpc.REQUEST] = rpc

        rpc_id = extract_between(rpc, '"id":', ',')
        if rpc_id is not None:
            item.items[LogRpc.REQUEST_ID] = int(rpc_id)

        # Default response until we know better (this item *could* be at the end of a log, so it's not definitive)
        item.items[LogRpc.RESULT_CODE] = RpcResult.NO_RESPONSE
    return result


def parse_request_as(item: LogEntry):
    """
    Check for and parse an AS request

    mod = com.sky.as.proxy
    Line contains
        HTTP Request received
    """
    result = False

    if item.items.get("module") == "com.sky.as.proxy":
        print("AS call!!!")

        rpc = find_after_text(item.raw, "HTTP Request received.", 50, 100)
        if rpc is not None:
            print("  AS request " + item.raw)
            result = True
            LogRpc.set_rpc_type(item, RpcType.AS_REQ)
            item.items[LogRpc.REQUEST] = rpc

            rpc_id = extract_between(rpc, 'httpRequestHandle: ', ',')
            if rpc_id is not None:
                item.items[LogRpc.REQUEST_ID] = int(rpc_id)

            # Default response until we know better (this item *could* be at the end of a log, so it's not definitive)
            item.items[LogRpc.RESULT_CODE] = RpcResult.NO_RESPONSE
        else:
            print("NOT request:" + item.raw)
    return result


def parse_response(item: LogEntry):
    result = False
    # 2024 Feb 21 17:18:09.504372 WPEFramework[9569]:  [15747] INFO [JsonRpcInterface.h:111] onMessage: On message: {"result":{"success":true},"id":1,"jsonrpc":"2.0"}
    rpc_resp = find_after_text(item.raw, 'onMessage: On message: {"result"', 85, 10)
    if rpc_resp is not None:
        result = True
        LogRpc.set_rpc_type(item, RpcType.BRIDGE_RESP)

        # Add the result prefix back in...
        rpc_resp = '{"result"' + rpc_resp
        item.items[LogRpc.RESPONSE] = rpc_resp

        success = None
        try:
            json_resp = json.loads(rpc_resp)
            success = get_json_node(json_resp, ["result", "success"])

            if success is not None:
                item.items[LogRpc.RESPONSE_RESULT] = success
                if success:
                    item.items[LogRpc.RESULT_CODE] = RpcResult.SUCCESS
                else:
                    item.items[LogRpc.RESULT_CODE] = RpcResult.FAIL
            else:
                item.items[LogRpc.RESULT_CODE] = RpcResult.NO_SUCCESS_FIELD

            rpc_resp_id = json_resp.get("id")
            if rpc_resp_id is not None:
                item.items[LogRpc.RESPONSE_ID] = rpc_resp_id

        except json.decoder.JSONDecodeError as err:
            item.items[LogRpc.RESULT_CODE] = RpcResult.JSON_PARSE_ERROR
            print("JSON decode error: " + str(err))
            str_len = len(rpc_resp)
            if str_len > 200:
                print("  *Could* be truncated JSON as response was long: " + str(str_len))

    return result


def parse_response_as(item: LogEntry):
    result = False

    """
    2023 Dec 19 11:22:39.783876 com.sky.as.proxy[8052]:  HTTP response sent.    httpRequestHandle: 250, httpStatus: 200 httpMethod: 0, Port: 9001, URI: /as/system/setting/voice.farfield
                                                         ^
    2025-02-27T10:18:05.799Z com.sky.as.proxy[7435]:  M AS_WEB_SERVER_RequestResponseLogger.cpp:LogReceivedRequest:138 T:3decc4f1 HTTP Request received. httpRequestHandle: 1772, httpMethod: 0, Port: 9001, URI: /as/system/deviceinformation
    2025-02-27T10:18:30.744Z com.sky.as.proxy[7435]:  M AS_WEB_SERVER_RequestResponseLogger.cpp:LogSendResponse:345 T:3decc4f1 HTTP response sent.    httpRequestHandle: 1772, httpStatus: 200 httpMethod: 0, Port: 9001, URI: /as/system/deviceinformation
                                                                                                                               ^
    """

    rpc_resp = find_after_text(item.raw, 'HTTP response sent. ', 50, 100)
    if rpc_resp is not None:
        result = True
        LogRpc.set_rpc_type(item, RpcType.AS_RESP)

        item.items[LogRpc.RESPONSE] = rpc_resp

        http_status_text = extract_between(rpc_resp, "httpStatus: ", " ")
        http_status_code = to_int(http_status_text)

        if http_status_code is not None:
            success = http_status_code == 200
            item.items[LogRpc.RESPONSE_RESULT] = success
            if success:
                item.items[LogRpc.RESULT_CODE] = RpcResult.SUCCESS
            else:
                item.items[LogRpc.RESULT_CODE] = RpcResult.FAIL
        else:
            item.items[LogRpc.RESULT_CODE] = RpcResult.NO_SUCCESS_FIELD

        http_request_id_text = extract_between(rpc_resp, "httpRequestHandle: ", ",")
        http_request_id = to_int(http_request_id_text)

        if http_request_id is not None:
            item.items[LogRpc.RESPONSE_ID] = http_request_id

    return result


def link_responses(log: LogFile):
    """
    Link any responses to their requests.

    Implementation:
    Traverse backwards through log entries to find an unhandled response, then continue (backwards) to find the matching
    request (should be quite close).
    Keep a count of responses handled and if non-zero, repeat. This will eliminate overlapping requests.

    @param log:
    @return:
    """
    print("Link responses")
    current_response = None  # Any unhandled response that we are looking to pair with a request
    current_response_id = None
    links = 0  # The count to responses processed this pass

    for item in reversed(log.items):  # type: LogEntry

        if current_response is None:
            if LogRpc.is_response(item) and LogRpc.is_response_processed(item) is False:
                LogRpc.set_response_processed(item)
                links += 1
                current_response_id = item.items.get(LogRpc.RESPONSE_ID)
                if current_response_id is not None:
                    current_response = item
                    continue
                else:
                    current_response_id = item.items.get(LogRpc.RESPONSE_TIMEOUT_ID)
                    if current_response_id is not None:
                        current_response = item
                        continue
                    else:
                        print("Response with no ID: " + item.raw)
        else:
            if LogRpc.is_request(item):
                # Check IDs
                if LogRpc.request_matches_response(request=item, response=current_response):
                    print("Linking...")
                    item.items[LogRpc.LINKED_RESPONSE] = current_response
                    current_response.items[LogRpc.LINKED_REQUEST] = item
                    req_time = item.datetime
                    resp_time = current_response.datetime
                    time_span = TimeRange(req_time, end_time=resp_time)
                    item.items[LogRpc.RESPONSE_TIME] = time_span

                    #
                    item.items[LogRpc.RESULT_CODE] = current_response.items[LogRpc.RESULT_CODE]

                    # Reset for next item
                    current_response = None
    if links > 0:
        # Another pass is needed
        link_responses(log)


def parse_timeout(item: LogEntry):
    result = False
    # 2024 Feb 21 17:20:07.203126 WPEFramework[9569]:  [9577] ERROR [JsonRpcInterface.h:154] getAsyncResponse: Timeout for request/response ID:89
    request_id = find_after_text(item.raw, 'Timeout for request/response ID:', 100, 20)
    if request_id is not None:
        # Flagging this as a response (although a timeout is a bit different)
        LogRpc.set_rpc_type(item, RpcType.BRIDGE_RESP)
        item.items[LogRpc.RESPONSE_TIMEOUT_ID] = to_int(request_id.strip())

        item.items[LogRpc.RESPONSE] = find_after_text(item.raw, 'getAsyncResponse: ', 85, 20)
        result = True
    return result


def dump_bridge(log: LogFile):
    for item in log.items:  # type: LogEntry
        rpc = item.items.get("rpc")
        if rpc is not None:
            rpc_id = item.items.get("rpc_id")
            if rpc_id is None:
                rpc_id = ""
            print(str(item.datetime) + " : [" + str(rpc_id) + "] : " + rpc)
            resp = LogRpc.get_linked_response(item)
            if resp:
                print("  ===> " + str(item.datetime) + " : [" + str(rpc_id) + "] : " + rpc)

        else:
            rpc_resp = item.items.get("rpc_resp")
            if rpc_resp is not None:
                rpc_id = item.items.get("rpc_resp_id", "")
                rpc_result = item.items.get("rpc_resp_result", "")
                print(str(item.datetime) + " : [" + str(rpc_id) + "]=" + str(rpc_result) + " : " + rpc_resp)
            else:
                rpc_timeout_id = item.items.get("rpc_timeout_id")
                if rpc_timeout_id is not None:
                    print(str(item.datetime) + " : [" + str(rpc_timeout_id) + "]= TIMEOUT")


def serialise_log_items(log, type_filter: RpcType):
    result = []
    rpc_filter = RpcTypeFilter(type_filter)

    for item in log.items:
        rpc_type = LogRpc.get_rpc_type(item)
        if rpc_filter.passes(rpc_type):
            result.append(item.raw)

    return "".join(result)


def serialise_log_items_as_json(log, type_filter: RpcType):
    """
    [
    {
        "type": "AS",
        "request": {
            "raw": "the whole log line, JSON escaped..."
        },
        "response": {
            "raw": "as above"
        }
    },

    {
        "type": "RDK",
        "request": {etc},
        "response": {etc}
    },

]
    @param log:
    @param type_filter:
    @return:
    """
    result = []
    rpc_filter = RpcTypeFilter(type_filter)

    for item in log.items:
        item_obj = {}
        rpc_type = LogRpc.get_rpc_type(item)
        if rpc_filter.passes(rpc_type):
            type_name = "Bridge"
            if rpc_type == RpcType.AS_REQ:
                type_name = "AS"

            req_text = item.raw
            resp_item = LogRpc.get_linked_response(item)
            resp_text = ""
            if resp_item:
                resp_text = resp_item.raw

            item_obj["type"] = type_name
            item_obj["request"] = {"raw": item.raw}
            item_obj["response"] = {"raw": resp_item.raw}
            result.append(item_obj)

    return json.dumps(result, indent=4)
