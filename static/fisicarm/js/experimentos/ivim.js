import { montar, grafica, serie, pct } from "./panel.js";
import { ivim } from "../fisica/ivim.js";

montar("ivim",{
    controles:{f:["Fracción rápida","%",0,100,1,18],d:["D","µm²/ms",.3,2,.05,.8],
        rapida:["D*","µm²/ms",3,60,.5,20],b:["Valor b","s/mm²",0,1500,1,50]},
    acciones:{"Solo lenta":()=>({f:0}),"Solo rápida":()=>({f:100}),"Mezcla a b bajo":()=>({f:20,b:30}),"b alto":()=>({b:1000})},
    reto:"Observa la mezcla con b bajo. Aumenta D* y pasa a b alto. ¿Qué contribución domina la señal restante?",
    modelo:["S/S₀ = (1 − f) exp(−bD) + f exp(−bD*). En esta convención D* representa el coeficiente efectivo de la componente rápida. Se convierte de µm²/ms a mm²/s.",
        "f mide la fracción de señal rápida en b = 0. No equivale directamente a volumen vascular. Curvas sintéticas sin intercambio ni ruido. La vista ampliada conserva la escala vertical."],
    calcular(p){
        const f=b=>ivim(b,p.d,p.rapida,p.f/100),e=f(p.b);
        const curvas=fin=>[["Total",serie(fin,b=>f(b).total,300)],["Lenta",serie(fin,b=>f(b).lenta,300)],["Rápida",serie(fin,b=>f(b).veloz,300)]];
        return {datos:[["Señal total",pct(e.total)],["Aporte lento",pct(e.lenta)],["Aporte rápido",pct(e.veloz)]],
            vistas:[grafica("S/S₀ · b (s/mm²)",[0,1500],[0,1],curvas(1500),p.b),
                grafica("Ampliación · b (s/mm²)",[0,150],[0,1],curvas(150),p.b<=150?p.b:undefined)],
            pista:"Del total que queda en b = "+p.b+", el "+pct(e.veloz/e.total)+" corresponde a la componente rápida. Los tres valores superiores se refieren a S₀."};
    }
});
