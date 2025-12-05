import speech_recognition as sr
import pyttsx3
import webbrowser

def speak(text):
    """Converts text to speech"""
    engine.say(text)
    engine.runAndWait()

def recognize_speech():
    """Recognizes speech from the microphone"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=10)  # Increased timeout and phrase_time_limit
            print("Processing...")
            command = recognizer.recognize_google(audio)
            print(f"You said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            print("Sorry, I didn't catch that.")
            speak("Sorry, I didn't catch that.")
            return None
        except sr.RequestError:
            print("Could not request results; check your internet connection.")
            speak("Could not request results; check your internet connection.")
            return None
        except sr.WaitTimeoutError:
            print("Listening timed out, please try again.")
            speak("Listening timed out, please try again.")
            return None

def show_images_for_category(category):
    """Displays product images for the specified category"""
    for item in data:
        if category in item["category"].lower():
            webbrowser.open(item["image"])

def process_command(command):
    """Processes user commands and executes appropriate actions"""
    if not command:
        return

    if "add" in command and "to inventory" in command:
        try:
            words = command.split()
            quantity = int(words[words.index("add") + 1])
            product = " ".join(words[words.index("to") + 2:])
            for item in data:
                if product.lower() in item["name"].lower():
                    item["quantity"] += quantity
                    print(f"Added {quantity} units of {item['name']} to inventory.")
                    speak(f"Added {quantity} units of {item['name']} to inventory.")
                    return
            print("Product not found in inventory.")
            speak("Product not found in inventory.")
        except ValueError:
            print("Invalid command format.")
            speak("Invalid command format. Please try again.")

    elif "show products in" in command:
        category = command.split("in")[-1].strip().lower()
        category = category.replace("category", "").strip()
        
        print(f"Fetching products in category: {category}.")
        speak(f"Here are the products in the {category} category.")
        
        found = False
        for item in data:
            if category in item["category"].lower():
                print(f"- {item['name']} (Price: {item['price']}, Quantity: {item['quantity']})")
                found = True
        
        if not found:
            print(f"No products found in {category} category.")
            speak(f"No products found in the {category} category.")

    elif "show the image of" in command:  # Handle image display requests
        category = command.split("of")[-1].strip().lower()
        print(f"Fetching images for products in category: {category}.")
        speak(f"Here are the images of products in the {category} category.")
        show_images_for_category(category)

    elif "details of" in command:
        product_name = command.split("of")[-1].strip()
        for item in data:
            if product_name.lower() in item["name"].lower():
                print(f"Details of {item['name']}:\nPrice: {item['price']}\nCategory: {item['category']}\nQuantity: {item['quantity']}\nImage URL: {item['image']}")
                speak(f"Here are the details of {item['name']}.")
                return
        print("Product not found.")
        speak("Product not found.")

    else:
        print("Command not recognized.")
        speak("Command not recognized. Please try again.")

if __name__ == "__main__":
    engine = pyttsx3.init()
    speak("Welcome to the Smart Retail Assistant.")
    while True:
        user_command = recognize_speech()
        if user_command in ["exit", "quit", "stop"]:
            speak("Goodbye!")
            break
        process_command(user_command)