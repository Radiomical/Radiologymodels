import { positivo, rango } from "./base.js";

/** Datos sintéticos de amplitud unidad. Tiempos y constantes en ms.
 * Ajuste de un parámetro por mínimos cuadrados en la misma malla que el control.
 * Las perturbaciones fijas permiten comparar candidatos sobre las mismas medidas. */
export function ajustar(modelo,tiempos,{real,candidato,ruido,modo=0},min,max,paso) {
    rango(real,min,max); rango(candidato,min,max); rango(ruido,0,.2); positivo(paso);
    const observar=v=>modo?Math.abs(v):v;
    const medidas=tiempos.map((t,i)=>[t,observar(modelo(t,real)+ruido*Math.sin(13*(i+1)))]);
    const prediccion=(t,tau)=>observar(modelo(t,tau));
    const residuos=tau=>medidas.map(([t,v])=>[t,v-prediccion(t,tau)]);
    const error=tau=>residuos(tau).reduce((s,[,r])=>s+r*r,0)/tiempos.length;
    const errores=[];
    let mejor=min, minimo=Infinity;
    for(let tau=min;tau<=max;tau+=paso){
        const valor=error(tau);
        errores.push([tau,valor]);
        if(valor<minimo){minimo=valor;mejor=tau;}
    }
    return {medidas,residuos:residuos(candidato),errores,mejor,ecm:error(candidato),
        curva:t=>prediccion(t,candidato)};
}
