const taskField = document.querySelector("#task");
const sendButton = document.querySelector("#send");
const result = document.querySelector("#result");

const telegram = window.Telegram?.WebApp;
telegram?.ready();
telegram?.expand();

sendButton.addEventListener("click", () => {
  const task = taskField.value.trim();
  if (!task) {
    taskField.focus();
    return;
  }
  result.hidden = false;
  result.innerHTML = "<h3>Задание принято</h3><p>Это стартовая версия интерфейса. Следующим шагом подключим разбор задания с объяснениями. Пока можешь использовать поле, чтобы подготовить условие для обсуждения.</p>";
});
