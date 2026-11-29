
const taskField = document.querySelector("#task");
const sendButton = document.querySelector("#send");
const result = document.querySelector("#result");

const telegram = window.Telegram?.WebApp;
telegram?.ready();
telegram?.expand();

sendButton.addEventListener("click", async () => {
  const task = taskField.value.trim();

  if (task.length < 5) {
    result.hidden = false;
    result.textContent = "Введи условие задания.";
    return;
  }

  sendButton.disabled = true;
  sendButton.textContent = "Отправляем...";
  result.hidden = false;
  result.textContent = "Отправляем задание на сервер...";

  try {
    const response = await fetch("/api/solve", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({task})
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Ошибка сервера");
    }

    result.textContent = data.message;
  } catch (error) {
    result.textContent = "Не удалось отправить задание: " + error.message;
  } finally {
    sendButton.disabled = false;
    sendButton.innerHTML = 'Разобрать задание <span>→</span>';
  }
});
