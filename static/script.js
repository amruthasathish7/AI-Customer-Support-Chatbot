async function sendMessage() {

    const input = document.getElementById("user-input");
    const message = input.value.trim();

    if (message === "") {
        return;
    }

    const chatBox = document.getElementById("chat-box");


    // -----------------------------
    // Display user message
    // -----------------------------

    const userMessage = document.createElement("div");

    userMessage.className = "user-message";

    userMessage.textContent = message;

    chatBox.appendChild(userMessage);


    // Clear input
    input.value = "";


    // -----------------------------
    // Show thinking message
    // -----------------------------

    const botMessage = document.createElement("div");

    botMessage.className = "bot-message";

    botMessage.textContent = "Thinking...";

    chatBox.appendChild(botMessage);


    // Scroll to latest message
    chatBox.scrollTop = chatBox.scrollHeight;


    // -----------------------------
    // Send message to Flask
    // -----------------------------

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });


        const data = await response.json();


        // Display AI response
        botMessage.textContent = data.reply;


    } catch (error) {

        console.error(error);

        botMessage.textContent =
            "Sorry, something went wrong. Please try again.";

    }


    // Scroll to latest message
    chatBox.scrollTop = chatBox.scrollHeight;
}


// ==========================================
// ENTER KEY
// ==========================================

function handleKeyPress(event) {

    if (event.key === "Enter") {

        sendMessage();

    }

}


// ==========================================
// NEW CHAT
// ==========================================

async function newChat() {

    try {

        const response = await fetch(
            "/new-chat",
            {
                method: "POST"
            }
        );


        const data = await response.json();


        if (data.success) {

            const chatBox =
                document.getElementById("chat-box");


            chatBox.innerHTML = `

                <div class="bot-message">

                    Hello! 👋 How can I help you today?

                </div>

            `;

        }

    } catch (error) {

        console.error(error);

    }

}