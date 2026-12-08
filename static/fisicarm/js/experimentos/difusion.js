import { montar, grafica, serie, num, pct } from "./panel.js";
import { valorB, atenuacion, estimar } from "../fisica/difusion.js";

montar("difusion", {
    controles:{
        g:["Gradiente G","mT/m",0,60,1,35],d:["Duración δ","ms",5,25,1,18],
        D:["Separación Δ","ms",25,70,1,40],a:["ADC de A","µm²/ms",.3,2.5,.05,.7],
        b:["ADC de B","µm²/ms",.3,2.5,.05,1.4]
    },
    acciones:{"Referencia b = 0":()=>({g:0}),"G = 20":()=>({g:20}),"G = 40":()=>({g:40}),
        "Igualar ADC":p=>({b:p.a})},
    reto:"Compara G = 20 con G = 40 manteniendo δ y Δ. ¿Por cuánto se multiplica b? Comprueba qué ocurre con el ajuste al volver a b = 0.",
    modelo:[
        "Dos lóbulos rectangulares ideales. La gráfica recoge el signo efectivo en el marco del pulso de refocalización. Δ separa sus inicios y δ es la duración de cada uno. Se omiten rampas y gradientes de imagen.",
        "b = (γGδ)² (Δ − δ/3), con γ = 2π · 42,58 · 10⁶ rad/s/T. El cálculo usa T/m y segundos y convierte el resultado a s/mm². 1 µm²/ms equivale a 0,001 mm²/s.",
        "Con S₀ normalizada y TE constante, S(b)/S₀ = exp(−b · ADC). El ajuste usa −ln[S(b)/S₀]/b. Son datos sintéticos sin ruido, perfusión, anisotropía ni limitaciones del equipo."
    ],
    calcular({g,d,D,a,b}) {
        const peso = valorB(g,d,D);
        const f = adc => x=>atenuacion(x,adc/1000);
        const sa=f(a)(peso), sb=f(b)(peso);
        const fin=Math.max(2000,Math.ceil(peso/1000)*1000);
        const pulsos=[[0,0],[0,g],[d,g],[d,0],[D,0],[D,-g],[D+d,-g],[D+d,0],[100,0]];
        const ajuste = s=>num(estimar(peso,s)*1000,3);
        return {datos:[["Señal A",pct(sa)],["Señal B",pct(sb)],["Valor b",num(peso,0)+" s/mm²"]],
            vistas:[grafica("Gradiente (mT/m) · tiempo (ms)",[0,100],[-60,60],[["Gradiente efectivo",pulsos]]),
                grafica("S/S₀ · b (s/mm²)",[0,fin],[0,1],[["A",serie(fin,f(a),400)],["B",serie(fin,f(b),400)]],peso)],
            pista:peso===0 ? "Las señales valen S₀. Hace falta otro valor de b para estimar el ADC." :
                "ADC estimado a partir de b = 0 y la medida actual, en µm²/ms. A = "+ajuste(sa)+" · B = "+ajuste(sb)+"."};
    }
});
