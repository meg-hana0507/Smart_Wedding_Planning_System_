
// ============================================================
// SMART WEDDING PLANNING ASSISTANT
// FRONTEND CHATBOT
// ============================================================

const API_URL = "http://127.0.0.1:8000/chat";

const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");
const typingIndicator = document.getElementById("typing-indicator");
const clearButton = document.getElementById("clear-chat");
const followUpQuestions = document.getElementById("follow-up-questions");

const initialChat = chatMessages.innerHTML;

let conversationHistory = [];


// ============================================================
// TIME
// ============================================================

function getTime() {

    return new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });

}


// ============================================================
// ADD MESSAGE
// ============================================================

function addMessage(message, sender, module = null) {

    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user" ? "user-message" : "bot-message";

    const textElement = document.createElement("div");

    textElement.textContent = message;

    messageElement.appendChild(textElement);

    if (module && sender === "bot") {

        const moduleElement = document.createElement("small");

        moduleElement.className = "module-label";

        moduleElement.textContent =
            `Answered by: ${module.toUpperCase()} MODULE`;

        messageElement.appendChild(moduleElement);

    }

    const timeElement = document.createElement("span");

    timeElement.className = "message-time";

    timeElement.textContent = getTime();

    messageElement.appendChild(timeElement);

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


// ============================================================
// TYPING INDICATOR
// ============================================================

function showTyping(show) {

    typingIndicator.hidden = !show;

}


// ============================================================
// FOLLOW-UP QUESTIONS
// ============================================================

function showFollowUps() {

    followUpQuestions.innerHTML = "";

    const suggestions = [
        "Give me an overall wedding summary",
        "When is my wedding?",
        "Show my venue details",
        "What is my remaining budget?",
        "How many guests confirmed?",
        "Show my event schedule",
        "Show pending tasks"
    ];

    suggestions.forEach(question => {

        const button = document.createElement("button");

        button.className = "quick-btn";

        button.textContent = question;

        button.addEventListener("click", () => {

            sendMessage(question);

        });

        followUpQuestions.appendChild(button);

    });

}


// ============================================================
// SEND MESSAGE TO BACKEND
// ============================================================

async function sendMessage(question) {

    question = question.trim();

    if (!question || sendButton.disabled) {
        return;
    }

    addMessage(question, "user");

    userInput.value = "";

    sendButton.disabled = true;

    showTyping(true);

    try {

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: question
            })

        });

        if (!response.ok) {

            throw new Error(`HTTP Error: ${response.status}`);

        }

        const data = await response.json();

        if (!data.reply) {

            throw new Error("No response received from chatbot");

        }

        addMessage(
            data.reply,
            "bot",
            data.module || "general"
        );

        conversationHistory.push({
            role: "user",
            message: question
        });

        conversationHistory.push({
            role: "assistant",
            message: data.reply
        });

        showFollowUps();

    }

    catch (error) {

        console.error("Chatbot Error:", error);

        addMessage(
            "Sorry! I couldn't connect to the chatbot server. Please try again.",
            "bot"
        );

    }

    finally {

        showTyping(false);

        sendButton.disabled = false;

        userInput.focus();

    }

}


// ============================================================
// FORM SUBMISSION
// ============================================================

chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    sendMessage(userInput.value);

});


// ============================================================
// INITIAL QUICK QUESTIONS
// ============================================================

document.querySelectorAll(".quick-btn").forEach(button => {

    button.addEventListener("click", function() {

        sendMessage(this.dataset.question || this.textContent);

    });

});


// ============================================================
// CLEAR CHAT
// ============================================================

clearButton.addEventListener("click", function() {

    if (sendButton.disabled) {
        return;
    }

    chatMessages.innerHTML = initialChat;

    followUpQuestions.innerHTML = "";

    conversationHistory = [];

    userInput.value = "";

    showTyping(false);

    userInput.focus();

});


// ============================================================
// INITIALIZATION
// ============================================================

userInput.focus();
