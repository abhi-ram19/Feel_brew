import streamlit as st
import random
st.title("Rock Paper Scissors")
st.subheader("Lets play!")
st.text("This is a simple Rock Paper Scissors game which can be played with the computer or with another player.")

a=st.selectbox("Choose an option:", ["Vs Computer", "Vs Player"])

st.write(f"Lets start the {a} game!")

if a == "Vs Computer":
    user_choice = st.selectbox("Choose your move:", ["Rock", "Paper", "Scissors"])
    computer_choice = random.choice(["Rock", "Paper", "Scissors"])

    st.write(f"You chose {user_choice}")
    st.write(f"Computer chose {computer_choice}")

    if user_choice == computer_choice:
        st.info("It's a tie!")
    elif (user_choice == "Rock" and computer_choice == "Scissors") or \
         (user_choice == "Paper" and computer_choice == "Rock") or \
         (user_choice == "Scissors" and computer_choice == "Paper"):
        st.success("You won the game!")
    else:
        st.error("You lost the game!")
else:
    if a == "Vs Player":
        player1_choice = st.selectbox("Player 1, choose your move:", ["Rock", "Paper", "Scissors"])
        player2_choice = st.selectbox("Player 2, choose your move:", ["Rock", "Paper", "Scissors"])

        st.write(f"Player 1 chose {player1_choice}")
        st.write(f"Player 2 chose {player2_choice}")

        if player1_choice == player2_choice:
            st.info("It's a tie!")
        elif (player1_choice == "Rock" and player2_choice == "Scissors") or \
             (player1_choice == "Paper" and player2_choice == "Rock") or \
             (player1_choice == "Scissors" and player2_choice == "Paper"):  
            st.success("Player 1 won the game!")
        else:
            st.error("Player 2 won the game!")
