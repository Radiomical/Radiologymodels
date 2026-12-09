import { rango, positivo } from "./base.js";

/** Modelo biexponencial. f es fracción de señal inicial, b en s/mm².
 * D y D* en µm²/ms. Se usa D* como coeficiente total de la componente rápida. */
export function ivim(b,d,rapida,f) {
    rango(f,0,1); rango(b,0);
    if(positivo(rapida)<=positivo(d)) throw new RangeError("D* debe superar D");
    const lenta=(1-f)*Math.exp(-b*d/1000);
    const veloz=f*Math.exp(-b*rapida/1000);
    return {lenta,veloz,total:lenta+veloz};
}
