// ==========================================
// SEND MESSAGE
// ==========================================

async function sendMessage() {

    const input =
        document.getElementById("user-input");

    const message =
        input.value.trim();

    if (message === "") {
        return;
    }


    const chatBox =
        document.getElementById("chat-box");


    // ------------------------------------------
    // USER MESSAGE
    // ------------------------------------------

    const userMessage =
        document.createElement("div");

    userMessage.className =
        "user-message";

    userMessage.textContent =
        message;

    chatBox.appendChild(
        userMessage
    );


    // Clear input
    input.value = "";


    // ------------------------------------------
    // THINKING MESSAGE
    // ------------------------------------------

    const botMessage =
        document.createElement("div");

    botMessage.className =
        "bot-message";

    botMessage.textContent =
        "Thinking...";

    chatBox.appendChild(
        botMessage
    );


    chatBox.scrollTop =
        chatBox.scrollHeight;


    // ------------------------------------------
    // SEND TO FLASK
    // ------------------------------------------

    try {

        const response =
            await fetch(
                "/chat",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        message: message
                    })
                }
            );


        const data =
            await response.json();


        // --------------------------------------
        // DISPLAY AI RESPONSE
        // --------------------------------------

        botMessage.textContent =
            data.reply;


    } catch (error) {

        console.error(error);

        botMessage.textContent =
            "Sorry, something went wrong. Please try again.";

    }


    chatBox.scrollTop =
        chatBox.scrollHeight;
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

        const response =
            await fetch(
                "/new-chat",
                {
                    method: "POST"
                }
            );


        const data =
            await response.json();


        if (data.success) {

            const chatBox =
                document.getElementById(
                    "chat-box"
                );


            chatBox.innerHTML = `

                <div class="bot-message">

                    Hello! 👋

                    <br><br>

                    I'm your AI customer support
                    assistant.

                    <br><br>

                    How can I help you today?

                </div>

            `;

        }

    } catch (error) {

        console.error(error);

    }
}


// ==========================================
// SHOW CHAT HISTORY
// ==========================================

async function showHistory() {

    const modal =
        document.getElementById(
            "history-modal"
        );


    const historyList =
        document.getElementById(
            "history-list"
        );


    modal.style.display =
        "flex";


    historyList.innerHTML =
        "Loading...";


    try {

        const response =
            await fetch(
                "/history"
            );


        const history =
            await response.json();


        // --------------------------------------
        // NO HISTORY
        // --------------------------------------

        if (history.length === 0) {

            historyList.innerHTML = `

                <div class="empty-history">

                    💬

                    <p>
                        No conversations yet.
                    </p>

                </div>

            `;

            return;
        }


        // --------------------------------------
        // DISPLAY HISTORY
        // --------------------------------------

        historyList.innerHTML = "";


        history.forEach(
            conversation => {

                const item =
                    document.createElement(
                        "div"
                    );


                item.className =
                    "history-item";


                item.innerHTML = `

                    <div class="history-question">

                        <strong>
                            You
                        </strong>

                        <span>
                            ${escapeHtml(
                                conversation.user_message
                            )}
                        </span>

                    </div>


                    <div class="history-answer">

                        <strong>
                            AI
                        </strong>

                        <span>
                            ${escapeHtml(
                                conversation.bot_response
                            )}
                        </span>

                    </div>


                    <div class="history-time">

                        ${conversation.created_at}

                    </div>

                `;


                historyList.appendChild(
                    item
                );

            }
        );


    } catch (error) {

        console.error(error);

        historyList.innerHTML = `

            <p>
                Unable to load chat history.
            </p>

        `;

    }
}


// ==========================================
// CLOSE HISTORY
// ==========================================

function closeHistory() {

    const modal =
        document.getElementById(
            "history-modal"
        );


    modal.style.display =
        "none";
}


// ==========================================
// ESCAPE HTML
// ==========================================

function escapeHtml(text) {

    const div =
        document.createElement(
            "div"
        );

    div.textContent =
        text;

    return div.innerHTML;
}


// ==========================================
// CLOSE MODAL WHEN CLICKING OUTSIDE
// ==========================================

window.addEventListener(
    "click",
    function(event) {

        const modal =
            document.getElementById(
                "history-modal"
            );


        if (event.target === modal) {

            closeHistory();

        }

    }
);