import { montar, reloj, grafica, serie, num, pct } from "./panel.js";
import { mezclar } from "../fisica/oposicion.js";

montar("oposicion",{
    controles:{b0:["Campo B₀","T",0,1,1,1.5,{"1.5":"1,5 T","3":"3 T"}],
        te:["TE","ms",0,10,.0001,2.2],grasa:["Fracción grasa","%",0,100,1,50]},
    animar:"te",
    acciones:{"Oposición":p=>({te:mezclar(p.b0,0,0).periodo/2}),"En fase":p=>({te:mezclar(p.b0,0,0).periodo}),
        "Partes iguales":()=>({grasa:50})},
    reto:"Compara oposición y fase con amplitudes iguales. Cambia a 3 T y busca la nueva oposición. ¿Hay cancelación completa si la grasa aporta solo un 20 %?",
    modelo:["El agua define la fase cero. La grasa gira a −Δf con Δf = 3,5 · 10⁻⁶ · 42,58 · 10⁶ · B₀ Hz. La señal es |(1 − f) + f exp(−i2πΔf TE)| con TE en segundos.",
        "La primera oposición ocurre a medio periodo y la coincidencia se repite cada periodo. La magnitud mínima es |1 − 2f|. Cuando los vectores coinciden, sus trazos se superponen.",
        "Dos picos ideales sin relajación, interferencia de B₀ ni ambigüedad de reconstrucción. La fracción representa amplitudes sintéticas. No se realiza una separación Dixon clínica ni una medición de PDFF."],
    calcular({b0,te,grasa}){
        const m=t=>mezclar(b0,t,grasa/100),e=m(te);
        return {datos:[["Magnitud",pct(e.magnitud)],["Primera oposición",num(e.periodo/2,4)+" ms"],["Periodo",num(e.periodo,4)+" ms"]],
            vistas:[reloj("Suma compleja",[[e.agua,0],[e.gx,e.gy],[e.agua+e.gx,e.gy]],["Re","Im"],"Verde agua · violeta grasa · naranja suma"),
                grafica("Magnitud · TE (ms)",[0,10],[0,1],[["Agua + grasa",serie(10,t=>m(t).magnitud,500)]],te)],
            pista:"Fase relativa acumulada "+num(e.fase*180/Math.PI)+"° · Magnitud mínima posible "+pct(Math.abs(1-2*grasa/100))+"."};
    }
});
