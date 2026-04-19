// ===== УВЕДОМЛЕНИЕ =====
function showCartNotification(message) {
    let notification = document.getElementById("cart-notification");
    notification.innerText = message;
    notification.classList.add("show");

    setTimeout(() => {
        notification.classList.remove("show");
    }, 2000);
}

// ===== ДОБАВЛЕНИЕ В КОРЗИНУ =====
async function addToCart(productId) {
    const response = await fetch(`/add-to-cart/${productId}`, {
        method: 'POST'
    });

    if (response.ok) {
        showCartNotification("Добавлено в корзину 🛒");
    } else if (response.redirected) {
        window.location.href = response.url;
    }
}

// ===== АНИМАЦИЯ КАРТОЧЕК =====
document.addEventListener("DOMContentLoaded", () => {
    const cards = document.querySelectorAll(".product");

    cards.forEach((card, index) => {
        card.style.opacity = 0;
        card.style.transform = "translateY(20px)";

        setTimeout(() => {
            card.style.transition = "0.5s";
            card.style.opacity = 1;
            card.style.transform = "translateY(0)";
        }, index * 100);
    });
});

// ===== HOVER ЭФФЕКТ =====
document.addEventListener("mouseover", (e) => {
    if (e.target.closest(".product")) {
        e.target.closest(".product").style.boxShadow = "0 0 25px #00ffcc";
    }
});

document.addEventListener("mouseout", (e) => {
    if (e.target.closest(".product")) {
        e.target.closest(".product").style.boxShadow = "";
    }
});
function showCartNotification() {
    let n = document.getElementById("cart-notification");
    n.classList.add("show");
    setTimeout(() => n.classList.remove("show"), 2000);
}

async function addToCart(id) {
    const res = await fetch(`/add-to-cart/${id}`, { method: "POST" });

    if (res.ok) {
        showCartNotification();
    }
}