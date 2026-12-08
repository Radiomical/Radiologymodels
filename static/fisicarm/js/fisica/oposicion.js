import { rango, vuelta } from "./base.js";
import { separacion } from "./fases.js";

/** Dos picos únicos sin T2* ni campo local. Agua como referencia, grasa a menor frecuencia.
 * TE en ms y fracción de amplitud grasa en [0,1]. No estima PDFF. */
export function mezclar(b0,te,f) {
    rango(f,0,1);
    const hz=separacion(b0), periodo=1000/hz;
    const fase=-vuelta*rango(te,0)/periodo;
    const agua=1-f,gx=f*Math.cos(fase),gy=f*Math.sin(fase);
    return {agua,gx,gy,fase,periodo,magnitud:Math.hypot(agua+gx,gy)};
}
