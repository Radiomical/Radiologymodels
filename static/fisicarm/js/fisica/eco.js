/**
 * Nueve grupos de igual peso en el marco rotatorio, alineados en +x tras 90°.
 * t ≥ 0, TE y T2 positivos en ms. La semiamplitud df ≥ 0 está en Hz.
 * Cada vector se normaliza a su propio valor inicial. La señal relativa a M₀
 * es el módulo de la media compleja, no la media de los módulos.
 * Solo hay dispersión estática y T2 común. Sin difusión, movimiento ni errores de RF.
 */
export function estadoEco(t, te, t2, df, antes = false) {
    if (![t, te, t2, df].every(Number.isFinite) || t < 0 || te <= 0 || t2 <= 0 || df < 0) {
        throw new RangeError("Revisa el tiempo, TE, T2 y la dispersión de frecuencias.");
    }
    const amplitud = Math.exp(-t / t2);
    // El giro de 180° sobre x cambia φ por −φ. Cada grupo sigue girando
    // con su frecuencia original: −ω·TE/2 + ω·(t − TE/2) = ω·(t − TE).
    const pulso = t > te / 2 || (t === te / 2 && !antes);
    const tiempoFase = pulso ? t - te : t;
    let x = 0, y = 0, libreX = 0, libreY = 0;
    const vectores = [];
    for (let k = -4; k <= 4; k++) {
        const omega = 2 * Math.PI * (k * df / 4) / 1000; // rad/ms
        const vx = amplitud * Math.cos(omega * tiempoFase);
        const vy = amplitud * Math.sin(omega * tiempoFase);
        vectores.push({x: vx, y: vy});
        x += vx;
        y += vy;
        libreX += amplitud * Math.cos(omega * t);
        libreY += amplitud * Math.sin(omega * t);
    }
    x /= vectores.length;
    y /= vectores.length;
    return {vectores, x, y, eco: Math.hypot(x, y), libre: Math.hypot(libreX, libreY) / vectores.length};
}
