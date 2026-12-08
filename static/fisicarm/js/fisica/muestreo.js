import { rango, positivo, gammaHz, vuelta } from "./base.js";

/** Lectura cartesiana uniforme. FOV en mm, N muestras complejas, G en mT/m, T en ms.
 * FOV y N fijan G·T. Se resuelve la otra variable para no combinar entradas incompatibles.
 * El intervalo de muestreo es T/N. Se ignoran rampas, relajación y sobremuestreo. */
export function lectura(fov,n,{g,t}) {
    positivo(fov);
    if (!Number.isInteger(n) || n<2 || (g===undefined)===(t===undefined)) throw new RangeError("Lectura inválida");
    const area = n*1e9/(gammaHz*fov);
    if (g===undefined) g=area/positivo(t);
    else t=area/positivo(g);
    return {g,t,pixel:fov/n,banda:n*1000/t,dt:1000*t/n};
}

/** Muestreo de una franja cosenoidal en un FOV periódico y ampliación lineal.
 * Es una demostración de muestreo espacial, no una simulación de la PSF del equipo. */
export function franjas(n,ciclos,factor) {
    if (![32,64,128,256].includes(n) || ![1,2,4].includes(factor)) throw new RangeError("Matriz inválida");
    rango(ciclos,1,128);
    const original = x=>.5+.45*Math.cos(vuelta*ciclos*x);
    const muestras = Array.from({length:n},(_,i)=>original(i/n));
    const interpolada = Array.from({length:n*factor},(_,i)=>{
        const j = Math.floor(i/factor), f = (i%factor)/factor;
        return (1-f)*muestras[j]+f*muestras[(j+1)%n];
    });
    const aparente = Math.abs(ciclos-n*Math.round(ciclos/n));
    return {muestras,interpolada,aparente};
}
