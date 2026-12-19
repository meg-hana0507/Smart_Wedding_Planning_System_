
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

// Current time
function getTime() {
    return new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });
}

// Add chat message
function addMessage(message, sender) {
    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user" ? "user-message" : "bot-message";

    const textElement = document.createElement("div");
    textElement.textContent = message;

    const timeElement = document.createElement("span");
    timeElement.className = "message-time";
    timeElement.textContent = getTime();

    messageElement.appendChild(textElement);
    messageElement.appendChild(timeElement);

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Typing animation
function showTyping(show) {
    typingIndicator.hidden = !show;
}

// Follow-up questions
function showFollowUps() {
    followUpQuestions.innerHTML = "";

    const suggestions = [
        "Show my total budget",
        "How much have I paid?",
        "What is remaining?",
        "Show unpaid expenses",
        "Show payment history"
    ];

    suggestions.forEach(question => {
        const button = document.createElement("button");

        button.className = "quick-btn";
        button.textContent = question;
        button.dataset.question = question;

        followUpQuestions.appendChild(button);
    });
}

// Send message to backend
async function sendMessage(question) {
    question = question.trim();

    if (!question || sendButton.disabled) {
        return;
    }

    addMessage(question, "user");

    conversationHistory.push({
        role: "user",
        message: question
    });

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
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        if (!data.reply) {
            throw new Error("No reply received from backend");
        }

        addMessage(data.reply, "bot");

        conversationHistory.push({
            role: "assistant",
            message: data.reply
        });

        showFollowUps();

    } catch (error) {
        console.error("Chatbot error:", error);

        addMessage(
            "Sorry! I cannot connect to the server. Please check your backend.",
            "bot"
        );

    } finally {
        showTyping(false);
        sendButton.disabled = false;
        userInput.focus();
    }
}

// Form submission
chatForm.addEventListener("submit", function(event) {
    event.preventDefault();
    sendMessage(userInput.value);
});

// Quick questions and follow-ups using event delegation
chatMessages.addEventListener("click", function(event) {
    const button = event.target.closest(".quick-btn");

    if (button) {
        sendMessage(button.dataset.question);
    }
});

followUpQuestions.addEventListener("click", function(event) {
    const button = event.target.closest(".quick-btn");

    if (button) {
        sendMessage(button.dataset.question);
    }
});

// Clear conversation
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

// Initial focus
userInput.focus();
