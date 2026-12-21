const result = document.getElementById("result");
const initial = result.innerHTML;
const buttons = document.querySelectorAll("button[data-url]");
let currentRequest = 0;
let imageUrl = null;

function releaseImage() {
    if (imageUrl !== null) {
        URL.revokeObjectURL(imageUrl);
        imageUrl = null;
    }
}

async function showResult(button) {
    const request = ++currentRequest;
    buttons.forEach(item => item.classList.toggle("active", item === button));
    releaseImage();
    result.innerHTML = "<p>Загрузка...</p>";

    try {
        const response = await fetch(button.dataset.url);
        if (!response.ok) {
            const data = await response.json().catch(() => ({}));
            throw new Error(data.error || "Ошибка сервера");
        }

        if (button.dataset.kind === "value") {
            const data = await response.json();
            if (request !== currentRequest) return;
            const value = Number(data.value).toLocaleString("ru-RU", {
                minimumFractionDigits: data.unit ? 2 : 0,
                maximumFractionDigits: data.unit ? 2 : 0
            });
            result.innerHTML = "<h2></h2><p class='metric'></p>";
            result.querySelector("h2").textContent = data.label;
            result.querySelector(".metric").textContent = (value + " " + data.unit).trim();
        } else {
            const blob = await response.blob();
            if (request !== currentRequest) return;
            imageUrl = URL.createObjectURL(blob);
            result.innerHTML = "<img class='chart' alt='График'>";
            result.querySelector("img").alt = button.textContent;
            result.querySelector("img").src = imageUrl;
        }
    } catch (error) {
        if (request !== currentRequest) return;
        result.innerHTML = "<p class='error'></p>";
        result.querySelector("p").textContent = error.message;
    }
}

buttons.forEach(button => button.addEventListener("click", () => showResult(button)));

document.getElementById("clear").addEventListener("click", () => {
    currentRequest++;
    releaseImage();
    buttons.forEach(button => button.classList.remove("active"));
    result.innerHTML = initial;
});
