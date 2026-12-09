import { positivo, rango } from "./base.js";

/** Expansión de ln S a segundo orden. D en µm²/ms, b en s/mm², K adimensional.
 * Por encima de bDK=3 el polinomio predice crecimiento artificial. No extrapolar. */
export function dki(b,d,k) {
    const x=rango(b,0)*positivo(d)/1000;
    rango(k,0,3);
    const limite=k===0?Infinity:3000/(d*k);
    return {gauss:Math.exp(-x),senal:b>limite?null:Math.exp(-x+x*x*k/6),limite};
}
