import { rango, positivo, vuelta } from "./base.js";

/** GRE con destrucción completa de la coherencia transversal. TR y T1 en ms.
 * Mz empieza en equilibrio. Señal inmediatamente después de cada pulso, TE ideal cero. */
export function estacionario(tr,t1,angulo) {
    const e=Math.exp(-positivo(tr)/positivo(t1));
    const a=rango(angulo,0,90)*vuelta/360;
    const limite=(1-e)*Math.sin(a)/(1-e*Math.cos(a));
    return {e,a,limite,ernst:Math.acos(e)*360/vuelta};
}

export function excitaciones(tr,t1,angulo,n) {
    const {e,a}=estacionario(tr,t1,angulo);
    if(!Number.isInteger(n)) throw new RangeError("Número de pulsos inválido");
    rango(n,1,10000);
    let z=1;
    return Array.from({length:n},()=>{
        const s=z*Math.sin(a);
        z=1-e+e*z*Math.cos(a);
        return s;
    });
}
