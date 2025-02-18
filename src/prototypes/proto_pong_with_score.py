"""
Sure! I've added a scoring system to the Pong game. Here's the updated code:

RW: Copilot generated code
"""
import tkinter as tk

# Create the main window
root = tk.Tk()
root.title("Pong Game")

# Set the dimensions of the game window
WIDTH = 800
HEIGHT = 600

# Create a canvas for the game
canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

# Create the paddles and ball
paddle1 = canvas.create_rectangle(30, 200, 50, 300, fill="white")
paddle2 = canvas.create_rectangle(750, 200, 770, 300, fill="white")
ball = canvas.create_oval(390, 290, 410, 310, fill="white")

# Initialize the ball's movement direction
ball_dx = 3
ball_dy = -3

# Initialize the paddles' movement direction
paddle1_dy = 0
paddle2_dy = 0

# Initialize scores
score1 = 0
score2 = 0

# Create text objects for displaying scores
score_text1 = canvas.create_text(200, 50, text=f"Player 1: {score1}", fill="white", font=("Arial", 24))
score_text2 = canvas.create_text(600, 50, text=f"Player 2: {score2}", fill="white", font=("Arial", 24))


# Function to move the paddles
def move_paddles():
    canvas.move(paddle1, 0, paddle1_dy)
    canvas.move(paddle2, 0, paddle2_dy)

    # Get the current position of the paddles
    paddle1_pos = canvas.coords(paddle1)
    paddle2_pos = canvas.coords(paddle2)

    # Prevent paddles from moving out of bounds
    if paddle1_pos[1] <= 0:
        canvas.move(paddle1, 0, -paddle1_pos[1])
    if paddle1_pos[3] >= HEIGHT:
        canvas.move(paddle1, 0, HEIGHT - paddle1_pos[3])
    if paddle2_pos[1] <= 0:
        canvas.move(paddle2, 0, -paddle2_pos[1])
    if paddle2_pos[3] >= HEIGHT:
        canvas.move(paddle2, 0, HEIGHT - paddle2_pos[3])


# Function to move the ball
def move_ball():
    global ball_dx, ball_dy, score1, score2

    # Move the ball
    canvas.move(ball, ball_dx, ball_dy)

    # Get the current position of the ball
    ball_pos = canvas.coords(ball)

    # Bounce the ball off the top and bottom walls
    if ball_pos[1] <= 0 or ball_pos[3] >= HEIGHT:
        ball_dy = -ball_dy

    # Bounce the ball off the paddles
    if (ball_pos[0] <= canvas.coords(paddle1)[2] and
            canvas.coords(paddle1)[1] < ball_pos[3] and
            canvas.coords(paddle1)[3] > ball_pos[1]):
        ball_dx = -ball_dx

    if (ball_pos[2] >= canvas.coords(paddle2)[0] and
            canvas.coords(paddle2)[1] < ball_pos[3] and
            canvas.coords(paddle2)[3] > ball_pos[1]):
        ball_dx = -ball_dx

    # Reset the ball and update scores if it goes out of bounds
    if ball_pos[0] <= 0:
        score2 += 1
        update_scores()
        reset_ball()
    elif ball_pos[2] >= WIDTH:
        score1 += 1
        update_scores()
        reset_ball()


# Function to reset the ball to the center of the screen
def reset_ball():
    global ball_dx
    canvas.coords(ball, 390, 290, 410, 310)
    ball_dx = -ball_dx


# Function to update the scores displayed on the screen
def update_scores():
    global score_text1, score_text2
    canvas.itemconfig(score_text1, text=f"Player 1: {score1}")
    canvas.itemconfig(score_text2, text=f"Player 2: {score2}")


# Function to update the game state
def update_game():
    move_paddles()
    move_ball()
    root.after(20, update_game)


# Function to handle key presses
def key_press(event):
    global paddle1_dy, paddle2_dy

    if event.keysym == "w":
        paddle1_dy = -5
    elif event.keysym == "s":
        paddle1_dy = 5
    elif event.keysym == "Up":
        paddle2_dy = -5
    elif event.keysym == "Down":
        paddle2_dy = 5


# Function to handle key releases
def key_release(event):
    global paddle1_dy, paddle2_dy

    if event.keysym in ["w", "s"]:
        paddle1_dy = 0
    elif event.keysym in ["Up", "Down"]:
        paddle2_dy = 0


if __name__ == "__main__":
    # Bind key press and release events to their respective functions
    root.bind("<KeyPress>", key_press)
    root.bind("<KeyRelease>", key_release)

    # Start the game loop
    update_game()

    # Run the Tkinter event loop
    root.mainloop()

"""
This code now includes a scoring system that updates whenever the ball goes out of bounds. Player 1's score is displayed on the left, and Player 2's score is displayed on the right. You can try running this updated code on your local machine. If you need any further modifications or assistance, feel free to ask!
"""
