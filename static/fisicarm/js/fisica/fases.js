import { positivo, rango, vuelta, gammaHz } from "./base.js";

/** Modelo de dos picos. Separación positiva en Hz para B₀ en T y 3,5 ppm. */
export const separacion = b0=>gammaHz*positivo(b0)*3.5e-6;

/** Nueve grupos de igual peso. Fase central y paso angular en radianes.
 * La suma se normaliza al módulo inicial. En una cancelación la fase no está definida. */
export function conjunto(centro,paso) {
    rango(centro,-Number.MAX_VALUE);
    rango(paso,-Number.MAX_VALUE);
    const vectores=Array.from({length:9},(_,i)=>{
        const fase=centro+(i-4)*paso;
        return [Math.cos(fase),Math.sin(fase)];
    });
    const x=vectores.reduce((s,v)=>s+v[0],0)/9;
    const y=vectores.reduce((s,v)=>s+v[1],0)/9;
    const magnitud=Math.hypot(x,y);
    return {vectores,x,y,magnitud,fase:magnitud<1e-10?null:Math.atan2(y,x)*360/vuelta};
}
