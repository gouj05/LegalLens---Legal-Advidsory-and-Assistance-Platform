
document.addEventListener("DOMContentLoaded", function () {
    const main = document.querySelector(".dashboard-main");
    const newChatLink = document.getElementById("newLegalChatLink");

    if (!main) return;

    let conversationId = sessionStorage.getItem("legallens_conversation_id");
    let chatPanel = null;
    let messagesContainer = null;
    let input = null;
    let sendButton = null;
    let statusText = null;
    let isSending = false;

    function escapeDisplay(value) {
        return String(value ?? "");
    }

    function addMessage(role, content, sources = []) {
        const wrapper = document.createElement("div");
        wrapper.className = "mb-3";

        const heading = document.createElement("div");
        heading.className = "fw-semibold mb-1";
        heading.textContent = role === "user" ? "You" : "LegalLens";

        const body = document.createElement("div");
        body.className = "p-3 rounded border";
        body.style.whiteSpace = "pre-wrap";
        body.textContent = escapeDisplay(content);

        wrapper.appendChild(heading);
        wrapper.appendChild(body);

        if (role === "assistant" && sources.length > 0) {
            const sourceHeading = document.createElement("div");
            sourceHeading.className = "small fw-semibold mt-2";
            sourceHeading.textContent = "Reference documents";

            wrapper.appendChild(sourceHeading);

            sources.forEach(function (source) {
                const sourceLine = document.createElement("div");
                sourceLine.className = "small text-muted";
                sourceLine.textContent =
                    `${source.file_name || "Unknown"} — ${source.category || "General"}`;
                wrapper.appendChild(sourceLine);
            });
        }

        messagesContainer.appendChild(wrapper);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    function showWelcomeMessage() {
        messagesContainer.innerHTML = "";
        addMessage(
            "assistant",
            "Hello! Describe your legal concern in simple words. I can provide general legal information and possible next steps."
        );
    }

    function createChatInterface() {
        if (chatPanel) return;

        chatPanel = document.createElement("section");
        chatPanel.className = "card shadow-sm mt-4";
        chatPanel.id = "legalChatPanel";

        chatPanel.innerHTML = `
            <div class="card-header d-flex justify-content-between align-items-center flex-wrap gap-2">
                <div>
                    <h5 class="mb-1">LegalLens Assistant</h5>
                    <small class="text-muted">General legal information</small>
                </div>
                <button type="button" class="btn btn-outline-danger btn-sm" id="endChatBtn">
                    End Chat
                </button>
            </div>

            <div class="card-body">
                <div id="chatStatus" class="small text-muted mb-3" role="status"></div>
                <div id="chatMessages" class="mb-3"
                     style="height: 350px; overflow-y: auto;"></div>

                <form id="chatForm">
                    <label for="chatQuestion" class="form-label">
                        Describe your legal concern
                    </label>
                    <textarea
                        id="chatQuestion"
                        class="form-control mb-2"
                        rows="3"
                        minlength="5"
                        maxlength="5000"
                        placeholder="Ask concerns realted to property, consumer rights, employment, contracts, and more."
                        required
                    ></textarea>

                    <div class="d-flex justify-content-between align-items-center gap-2 flex-wrap">
                        <small class="text-muted">Avoid sharing passwords or unnecessary sensitive details.</small>
                        <button type="submit" class="btn btn-primary" id="sendChatBtn">
                            Send message
                        </button>
                    </div>
                </form>

                <p class="small text-muted mt-3 mb-0">
                    LegalLens provides general information, not professional legal advice.
                    AI-generated information may be incomplete or incorrect.
                </p>
            </div>
        `;

        main.appendChild(chatPanel);

        messagesContainer = document.getElementById("chatMessages");
        input = document.getElementById("chatQuestion");
        sendButton = document.getElementById("sendChatBtn");
        statusText = document.getElementById("chatStatus");

        document.getElementById("chatForm").addEventListener("submit", sendMessage);
        document.getElementById("endChatBtn").addEventListener("click", endChat);
    }

    function showChatView() {
        ["welcome-card", "action-section", "dashboard-disclaimer"].forEach(function (className) {
            const element = main.querySelector("." + className);
            if (element) element.hidden = true;
        });

        createChatInterface();
        chatPanel.hidden = false;
        chatPanel.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function showDashboardView() {
        if (chatPanel) chatPanel.hidden = true;

        ["welcome-card", "action-section", "dashboard-disclaimer"].forEach(function (className) {
            const element = main.querySelector("." + className);
            if (element) element.hidden = false;
        });
    }

    async function loadConversation() {
        if (!conversationId) {
            showWelcomeMessage();
            return;
        }

        statusText.textContent = "Restoring your conversation...";

        try {
            const response = await fetch(
                `/chat/${encodeURIComponent(conversationId)}`,
                { credentials: "same-origin" }
            );

            if (!response.ok) {
                if (response.status === 401 || response.status === 404) {
                    conversationId = null;
                    sessionStorage.removeItem("legallens_conversation_id");
                    showWelcomeMessage();
                    statusText.textContent =
                        "Your previous chat is not available in this login session. You can start a new chat.";
                    return;
                }

                throw new Error("Could not restore the conversation.");
            }

            const data = await response.json();
            messagesContainer.innerHTML = "";

            (data.messages || []).forEach(function (message) {
                addMessage(message.role, message.content, message.sources || []);
            });

            if (!data.messages || data.messages.length === 0) {
                showWelcomeMessage();
            }

            statusText.textContent = "";
        } catch (error) {
            statusText.textContent =
                "Could not load chat history. Please check your connection and try again.";
        }
    }

    async function sendMessage(event) {
        event.preventDefault();

        const question = input.value.trim();

        if (question.length < 5 || isSending) return;

        isSending = true;
        sendButton.disabled = true;
        statusText.textContent = "LegalLens is preparing a response...";

        try {
            const payload = { question: question };

            if (conversationId) {
                payload.conversation_id = Number(conversationId);
            }

            const response = await fetch("/chat/", {
                method: "POST",
                credentials: "same-origin",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to send your message.");
            }

            conversationId = String(data.conversation_id);
            sessionStorage.setItem("legallens_conversation_id", conversationId);

            addMessage("user", question);
            addMessage("assistant", data.answer, data.sources || []);

            input.value = "";
            statusText.textContent = data.disclaimer || "";
        } catch (error) {
            statusText.textContent = error.message;
        } finally {
            isSending = false;
            sendButton.disabled = false;
            input.focus();
        }
    }

    async function endChat() {
        if (!conversationId) {
            showDashboardView();
            return;
        }

        const confirmed = window.confirm(
            "End this chat permanently? Its conversation and messages will be deleted."
        );

        if (!confirmed) return;

        const endButton = document.getElementById("endChatBtn");
        endButton.disabled = true;
        statusText.textContent = "Ending chat...";

        try {
            const response = await fetch(
                `/chat/end?conversation_id=${encodeURIComponent(conversationId)}`,
                {
                    method: "POST",
                    credentials: "same-origin"
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Could not end this chat.");
            }

            conversationId = null;
            sessionStorage.removeItem("legallens_conversation_id");

            showDashboardView();
            window.alert("Chat ended successfully. Your conversation and its messages were deleted.");
        } catch (error) {
            statusText.textContent = error.message;
            endButton.disabled = false;
        }
    }

    window.startLegalChat = async function (requestNew = false) {
        showChatView();

        if (requestNew && conversationId) {
            statusText.textContent =
                "End your current chat before starting another one. This keeps your unfinished conversation available.";
            await loadConversation();
            return;
        }

        await loadConversation();
        input.focus();
    };

    if (newChatLink) {
        newChatLink.addEventListener("click", function (event) {
            event.preventDefault();
            window.startLegalChat(true);
        });
    }

    const logoutLink = document.querySelector('a[href="/auth/logout"]');

    if (logoutLink) {
        logoutLink.addEventListener("click", function () {
            sessionStorage.removeItem("legallens_conversation_id");
        });
    }
});
