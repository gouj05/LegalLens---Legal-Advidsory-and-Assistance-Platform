
const startChatBtn = document.getElementById("startChatBtn");
const findConsultantBtn = document.getElementById("findConsultantBtn");

if (startChatBtn) {
    startChatBtn.addEventListener("click", function () {
        if (typeof window.startLegalChat === "function") {
            window.startLegalChat();
        }
    });
}

if (findConsultantBtn) {
    findConsultantBtn.addEventListener("click", function () {
        alert("Consultant directory will be available soon!");
    });
}
