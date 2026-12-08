document.addEventListener("DOMContentLoaded", () => {
  // Tự động ẩn thông báo sau 4 giây
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach((el) => {
    setTimeout(() => {
      el.style.transition = "opacity 0.4s ease";
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 400);
    }, 4000);
  });

  // Xác nhận trước khi xóa dữ liệu
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      const msg = form.getAttribute("data-confirm") || "Bạn có chắc chắn muốn xóa?";
      if (!confirm(msg)) {
        e.preventDefault();
      }
    });
  });
});
