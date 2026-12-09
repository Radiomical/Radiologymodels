import { positivo, rango } from "./base.js";
import { bolo } from "./bolo.js";

/** Convolución causal discreta. La integral requiere multiplicar por el paso temporal en s. */
export function convolucion(a,b,dt) {
    positivo(dt);
    return a.map((_,i)=>{
        let suma=0;
        for(let j=0;j<=i && j<b.length;j++) suma+=a[i-j]*b[j];
        return suma*dt;
    });
}

/** AIF de área unidad, transporte exponencial normalizado y residuo R(0)=1.
 * Retraso, dispersión y MTT en s. Flujo en ml/100 g/min. Concentraciones relativas. */
export function arterial({retraso,disp,mtt,flujo,impulso}) {
    const dt=.25, tiempos=Array.from({length:241},(_,i)=>i*dt);
    positivo(mtt); positivo(flujo); rango(disp,0,10); rango(retraso,0,20);
    const normalizar=a=>{
        const area=a.reduce((s,v)=>s+v,0)*dt;
        return a.map(v=>v/area);
    };
    const entrada=normalizar(tiempos.map(t=>impulso?Number(t===0):bolo(t,3,4)));
    const transporte=normalizar(tiempos.map(t=>disp===0 ? Number(t===Math.round(retraso/dt)*dt) :
        t<retraso ? 0 : Math.exp(-(t-retraso)/disp)));
    const local=convolucion(entrada,transporte,dt);
    const residuo=tiempos.map(t=>Math.exp(-t/mtt));
    const tejido=convolucion(local,residuo,dt).map(v=>v*flujo/60);
    return {tiempos,entrada,local,residuo,tejido};
}
