import { montar, grafica, num, pct } from "./panel.js";
import { dsc } from "../fisica/dsc.js";

montar("dsc",{
    controles:{te:["TE","ms",5,80,1,30],altura:["Pico de ΔR2*","s⁻¹",0,60,1,25],llegada:["Llegada","s",0,20,1,8],
        pico:["Tiempo hasta el pico","s",2,10,.5,5],t:["Instante","s",0,60,.1,13]},animar:"t",
    acciones:{"Ir al pico":p=>({t:p.llegada+p.pico}),"Sin bolo":()=>({altura:0}),"TE corto":()=>({te:15}),"TE largo":()=>({te:60})},
    reto:"Conserva el mismo bolo y alterna los dos TE. ¿Por qué cambia la profundidad de la caída de señal y se mantiene el área de ΔR2*?",
    modelo:["Se sintetiza un primer paso con forma de gamma-variante. Si x es el tiempo desde la llegada dividido por el tiempo al pico, ΔR2* = altura · x³ exp[3(1 − x)] para x positivo.",
        "S/S₀ = exp(−TE · ΔR2*) con TE en segundos. Se reconstruye ΔR2* = −ln(S/S₀)/TE y se integra entre 0 y 60 s por trapecios. El área es adimensional.",
        "Se omiten fuga, recirculación, ruido y efectos T1. La integral finita puede truncar la cola. Esta área aislada no proporciona un volumen sanguíneo absoluto."],
    calcular(p){
        const e=dsc(p),i=Math.round(10*p.t);
        return {datos:[["S/S₀",pct(e.senal[i][1])],["ΔR2*",num(e.tasas[i][1],2)+" s⁻¹"],["Área (0–60 s)",num(e.area,2)]],
            vistas:[grafica("Señal relativa · tiempo (s)",[0,60],[0,1],[["S/S₀",e.senal]],p.t),
                grafica("ΔR2* (s⁻¹) · tiempo (s)",[0,60],[0,60],[["Tasa recuperada",e.tasas]],p.t)],
            pista:p.altura ? "El mínimo de señal se alcanza a los "+num(p.llegada+p.pico)+" s. La línea vertical recorre ambas curvas." : "Sin bolo, la señal permanece en su valor basal y el área es cero."};
    }
});
