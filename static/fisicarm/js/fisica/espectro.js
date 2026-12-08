import { positivo, rango, vuelta } from "./base.js";
import { fft } from "./fourier.js";

/**
 * FID complejo en banda base. Frecuencias en Hz, fases en grados, amplitudes relativas,
 * T2* común en ms. Dos resonancias independientes. Sin acoplamiento ni fase instrumental.
 * El ruido gaussiano por cuadratura repite la misma realización al ajustar los controles.
 */
export function espectro({fa,fb,aa,ab,pa,pb,t2,ruido}) {
    const n = 512, fs = 1024;
    for (const f of [fa,fb]) rango(f,-fs/2,fs/2-2);
    for (const a of [aa,ab,ruido]) rango(a,0,1);
    for (const p of [pa,pb]) rango(p,-180,180);
    positivo(t2);
    let semilla = 386;
    function azar() {
        semilla = (Math.imul(1664525,semilla)+1013904223) >>> 0;
        return (semilla+0.5)/4294967296;
    }
    const real = [], imag = [], tonoA = [], tonoB = [];
    for (let i=0; i<n; i++) {
        const t = i/fs, envolvente = Math.exp(-1000*t/t2);
        const a = vuelta*(fa*t+pa/360), b = vuelta*(fb*t+pb/360);
        const r = ruido*Math.sqrt(-2*Math.log(azar())), fase = vuelta*azar();
        tonoA.push(aa*envolvente*Math.cos(a));
        tonoB.push(ab*envolvente*Math.cos(b));
        real.push(tonoA[i]+tonoB[i]+r*Math.cos(fase));
        imag.push(envolvente*(aa*Math.sin(a)+ab*Math.sin(b))+r*Math.sin(fase));
    }
    const re = real.slice(), im = imag.slice();
    fft(re,im);
    // Desplazar el origen al centro conserva el signo de las frecuencias.
    const magnitud = re.map((_,i) => {
        const j = (i+n/2)%n;
        return [(i-n/2)*fs/n,Math.hypot(re[j],im[j])/n];
    });
    const pico = magnitud.reduce((a,b) => a[1] > b[1] ? a : b);
    // Recuperar el índice sin desplazar. La fase de un pico nulo es indeterminada.
    const indice = (n + pico[0]*n/fs)%n;
    const fasePico = pico[1] < 1e-10 ? null : Math.atan2(im[indice],re[indice])*360/vuelta;
    return {real,imag,tonoA,tonoB,magnitud,pico,fasePico,fs};
}
