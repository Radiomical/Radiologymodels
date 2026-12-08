import { rango, positivo, gammaHz, vuelta } from "./base.js";
import { conjunto } from "./fases.js";

/** Excitación en t=0. Lóbulo previo negativo y lectura positiva contiguos.
 * Amplitudes en mT/m, tiempos en ms y frecuencia común en Hz. Nueve posiciones
 * desde −1 a +1 mm a pasos de 0,25 mm, sin relajación ni movimiento. */
export function gradienteEco({previo,d,g,dur,df},t) {
    positivo(previo); positivo(d); positivo(g); positivo(dur);
    rango(df,-500,500); rango(t,0,d+dur);
    const area=-previo*Math.min(t,d)+g*Math.max(0,t-d);
    const k=gammaHz*area*1e-6;
    const cruce=d+previo*d/g;
    const fase=vuelta*df*t/1000;
    return {k,area,te:cruce<=d+dur?cruce:null,faseComun:fase,...conjunto(fase,vuelta*k*.00025)};
}
