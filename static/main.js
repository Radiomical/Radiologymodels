const notice = document.getElementById('aviso-cookies');
const backdrop = document.getElementById('fondo-aviso-cookies');
const accept = document.getElementById('btn-aceptar-cookies');

function recordConsent() {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ event: 'cookies-aceptadas' });
}

if (localStorage.getItem('cookies-aceptadas')) {
    recordConsent();
} else {
    notice.classList.add('activo');
    backdrop.classList.add('activo');
}

accept.addEventListener('click', () => {
    localStorage.setItem('cookies-aceptadas', 'true');
    notice.classList.remove('activo');
    backdrop.classList.remove('activo');
    recordConsent();
});
