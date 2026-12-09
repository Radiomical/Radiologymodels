import { positivo, rango } from "./base.js";
import { bolo } from "./bolo.js";

/** Razón S/S₀ positiva, TE en ms y ΔR2* en s⁻¹. */
export function tasa(senal,te) {
    return -1000*Math.log(positivo(senal))/positivo(te);
}

/** Curva de 60 s muestreada a 10 Hz. Integral por trapecios de las tasas recuperadas. */
export function dsc({te,llegada,pico,altura}) {
    positivo(te); rango(altura,0,100);
    const senal=[],tasas=[];
    let area=0;
    for(let i=0;i<=600;i++){
        const t=i/10, r=altura*bolo(t,llegada,pico);
        const s=Math.exp(-te*r/1000);
        senal.push([t,s]);
        tasas.push([t,tasa(s,te)]);
        if(i) area+=(tasas[i-1][1]+tasas[i][1])*.05;
    }
    return {senal,tasas,area};
}
