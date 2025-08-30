document.addEventListener("DOMContentLoaded", () => {
  const appointmentForm = document.getElementById("appointment-form");
  const appointmentList = document.getElementById("appointment-list");
  const socket = io();

  socket.on("notification", (data) => {
    alert(data.message);
  });

  window.deleteAppointment = function (id, element) {
    fetch("/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          element.remove();
          alert("Appointment deleted successfully.");
        } else {
          alert("Failed to delete appointment: " + data.message);
        }
      })
      .catch((err) => {
        alert("Error deleting appointment.");
        console.error(err);
      });
  };

  appointmentForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = document.getElementById("name").value.trim();
    const date = document.getElementById("date").value.trim();
    const time = document.getElementById("time").value.trim();
    const purpose = document.getElementById("purpose").value.trim();

    if (!name || !date || !time || !purpose) {
      alert("Please fill in all fields.");
      return;
    }

    fetch("/book", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, date, time, purpose }),
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          const li = document.createElement("li");
          li.className = "appointment-item flex justify-between items-start p-4 bg-white/80 backdrop-blur rounded-xl shadow";
          li.innerHTML = `
            <div>
              <p><strong>${name}</strong></p>
              <p>${date} – ${time}</p>
              <p class="text-sm text-gray-600">Purpose: ${purpose}</p>
            </div>
            <button onclick="deleteAppointment(${data.id}, this.parentElement)" class="text-red-500 hover:text-red-700">🗑️</button>
          `;
          appointmentList.prepend(li);
          appointmentForm.reset();
        } else {
          alert("Booking failed: " + data.message);
        }
      })
      .catch((err) => {
        alert("Error booking appointment.");
        console.error(err);
      });
  });
});
