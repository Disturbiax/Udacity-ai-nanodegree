from logging import exception
import os
from openai import OpenAI
from typing import List, Dict, Optional
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()

class customer_service_bot:
    # self = object inside a class,
    # __init__ is a special method in Python that is called when an object
    # is created from a class and allows the class to initialize the attributes of the class.
    # self is a reference to the current instance of the class
    # and is used to access variables that belong to the class.
    # openai is a library that provides a simple interface to interact with
    # OpenAI's API, allowing developers to easily integrate AI capabilities into their applications.
    # base_url is a parameter for the OpenAI class imported at the beginning, and the `api_key`
    # argument uses the API key provided in the init.
    # the base URL for the OpenAI API is used to make requests to the API.
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.openai_client = OpenAI(
            base_url="https://openai.vocareum.com/v1",
            api_key=api_key,
        )
        self.model = model
        self.conversation_history: List[Dict[str, str]] = []
        self.conversation_history.append({
            "role": "system",
            "content": self.system_prompt(),
        })

    def system_prompt(self) -> str:
        return """You are a helpful customer service bot. Your role is to assist customers with:
                    - Order status and tracking
                    - Product information and recommendations
                    - Return and refund policies
                    - Technical support issues
                    - Account questions"""  

    def classify_intent(self, message: str) -> str:
        """
        Classify the customer's intent to route to the appropriate handler.
        Args:
            message: The customer's message
        Returns:
            Intent category
        """
        classification_prompt = f"""Classify the customer's intent to route to the appropriate handler.
        Customer message: {message}"""
        #classification prompt is a local variable hence self is not used here. 
        # The classify_intent method takes a customer message as input and 
        # generates a classification prompt that asks the model to classify the customer's intent. 
        # The prompt includes the customer's message and instructs the model 
        # to determine the appropriate handler for the inquiry.
        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": classification_prompt}],
                temperature=0,
                max_tokens=50,
            )

            intent = response.choices[0].message.content.strip().lower()
            valid_intents = [
                "order_status",
                "product_info",
                "return_refund",
                "technical_support",
                "account_questions",
                "general",
            ]
            if intent not in valid_intents:
                intent = "general"
            return intent
        except Exception as e:
            print(f"Error in classifying intent: {e}")
            return "general"
        #have try and except block to handle any exceptions that may occur during the API call.

    def generate_response(self, user_message: str, intent:Optional[str]=None)-> str:
        """Generate a response to the user's message.the response will come from API call to the model.
        Args:
            user_message: The customer's message
            intent: Optional intent classification
        Returns:
            The bot's response
        """

        if intent is None:
            intent = self.classify_intent(user_message)

        self.conversation_history.append({
            "role": "user",
            "content": user_message,
        })

        # add try and except block to handle any exceptions that may occur during the API call.
        try:
            response = self.openai_client.chat.completions.create(
                model = self.model,
                messages = self.conversation_history,
                temperature = 0.7,
                max_tokens = 300,
            )

        except Exception as e:
            error_message = f"I am getting error while getting response: {e}"
            print(error_message);
            return error_message

        assistant_message = response.choices[0].message.content.strip()
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message,
        })
        return assistant_message

    def reset_converation(self):
        """This function is created to reset the conversation history to the initial state,
        which includes only the system prompt. 
        This can be useful if you want to start a new conversation with the bot without any previous context."""
        self.conversation_history = [{
            "role" :"system",
            "content": self.system_prompt()
        }]
        print("Converation history is reset- Start fresh")

    def get_converation_summary(self)-> str:
        #this function is created to get a summary of the conversation history.
        # It uses the OpenAI API to generate a summary of the conversation based on the messages in the conversation history. 
        # The summary is returned as a string.

        #First check if any user messages or assitant messages exist in the conversation
        if len(self.conversation_history) <= 1:
            print("No converation exists yet to summarize")
            return ("No conversation exists yet to summarize. Please have a conversation with the bot first.")

        summary_prompt = "Summarize the following conversation between a customer and a customer service bot:\n\n." \
        "Conscise the converation in 2-3 sentences and high light discussed based on the customer concerns, information bot provided and it's current status"

        #Understand that summary prompt is a again a user message or input to the bot
        #pass this to the a message variable with summary_prompt as input context and let the bot reply 

        summary_message = self.conversation_history + [{
            "role": "user",
            "content": summary_prompt
        }]

        #talking to API so always have try and except block to handle any exceptions that may occur during the API call.
        try:
            response = self.openai_client.chat.completions.create(
                model = self.model,
                messages = summary_message,
                temperature = 0.7,
                max_tokens = 170,)

        except Exception as e:
            error_message = f"Error while getting conversation summary: {e}"
            print(error_message)
            return "Unable to generate summary at this time. Please try again later."

            return response.choices[0].message.content.strip()

def main():
            # Example/Demo usage of the customer_service_bot class

            api_key = os.getenv("OPENAI_API_KEY")  # Ensure you have set your OpenAI API key in the environment variable in the env file 
            #This is will store the actual value of the api key.
            
            if not api_key:
                print("Please set the API key in the enviornment variable 'OPENAI_API_KEY'.")
                return
            #here return means exit the program and stop executing the main - rest of the code

            #Initiate the class with bot as the object and pass the api key to it.
            bot = customer_service_bot(api_key=api_key)

            print("Welcome to the Customer Service Bot!")

            #idea for users when they run the bot 
            sample_questions = [
                "Where is my order?",
                "Can you recommend a product for me?",
                "I want to return an item.",
                "I'm having trouble with my account.",
                "How do I reset my password?",
            ]

            #create a list/array of questions #use loop to iterate through the list and get the response

            for i, q in enumerate(sample_questions, start=1):
                print(f"{i},{q}")

            #this line will create the list above in a format that user can see 1, Where is my order? 2, Can you recommend a product for me? etc

            #chat loop to interact with the bot
            while True:
                try:
                    #when you chat with the bot, you see "You: " to indicate that you can type your message.
                    user_input = input("You: ").strip()
                    #means stop the program and wait for the user input 
                    #The program will display You
                    if not user_input:
                        print("Enter your message")
                        continue
                    #handle command to reset the conversation history
                    if user_input.lower() == "reset conversation":
                        bot.reset_converation()
                        continue
                    if user_input.lower() == "summary":
                        bot.get_converation_summary()
                        continue
                    if user_input.lower() == "exit":
                        print("Exiting the bot. Goodbye!")
                        break

                    #generate response from the bot
                    response = bot.generate_response(user_input)
                    print(f"\nBot: {response}\n")

                except KeyboardInterrupt:
                    print("\n\nSession interrupted. Goodbye!")
                    break
                except Exception as e:
                    print(f"\nError: {e}")
                    print("Type 'quit' to exit or continue chatting.\n")


if __name__ == "__main__":
    main()     

                    
