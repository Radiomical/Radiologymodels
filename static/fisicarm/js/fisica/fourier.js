import { vuelta } from "./base.js";

/**
 * FFT compleja radix 2. Modifica los dos vectores de trabajo, sin tocar las muestras originales.
 * Convención exp(−i2πkn/N) en la directa. Solo la inversa divide por N.
 */
export function fft(re, im, inversa = false) {
    const n = re.length;
    if (!n || (n & (n-1)) || im.length !== n) throw new RangeError("Longitud FFT inválida");
    // Permutación por inversión de bits para combinar subseries pares e impares.
    for (let i=1,j=0; i<n; i++) {
        let bit = n >> 1;
        while (j & bit) { j ^= bit; bit >>= 1; }
        j ^= bit;
        if (i < j) {
            [re[i],re[j]] = [re[j],re[i]];
            [im[i],im[j]] = [im[j],im[i]];
        }
    }
    for (let paso=2; paso<=n; paso*=2) {
        for (let k=0; k<paso/2; k++) {
            const fase = (inversa ? 1 : -1)*vuelta*k/paso;
            const c = Math.cos(fase), s = Math.sin(fase);
            for (let i=k; i<n; i+=paso) {
                const j = i + paso/2;
                const a = re[j]*c - im[j]*s, b = im[j]*c + re[j]*s;
                re[j] = re[i]-a;
                im[j] = im[i]-b;
                re[i] += a;
                im[i] += b;
            }
        }
    }
    if (inversa) for (let i=0; i<n; i++) {
        re[i] /= n;
        im[i] /= n;
    }
}
