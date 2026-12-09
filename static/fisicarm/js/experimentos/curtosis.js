import { montar, grafica, serie, num, pct } from "./panel.js";
import { dki } from "../fisica/curtosis.js";

montar("curtosis",{
    controles:{d:["Difusividad","µm²/ms",.3,2,.05,.9],k:["Curtosis K","",0,2.5,.05,1],
        fin:["b máximo","s/mm²",500,5000,100,3000],b:["b observado","s/mm²",0,3000,10,1500]},
    limites:p=>({b:p.fin}),animar:"b",
    acciones:{"Difusión gaussiana":()=>({k:0}),"Explorar el límite":()=>({k:1.5,d:1,fin:4000,b:3000})},
    reto:"Fija K en cero y compara las curvas. Explora el límite y observa dónde se interrumpe la predicción DKI.",
    modelo:["Con x = bD tras convertir D a mm²/s, ln(S/S₀) ≈ −x + x²K/6. Se compara con exp(−x). Se supone una dirección fija y señal sin ruido.",
        "Si K > 0, la derivada del exponente se anula en bDK = 3. Por encima la expansión truncada vuelve a crecer y se omite. Es un límite matemático de monotonía. Los términos de orden superior pueden ser importantes mucho antes.",
        "El ejemplo no define un intervalo clínico válido ni estima curtosis a partir de datos reales."],
    calcular(p){
        const f=b=>dki(b,p.d,p.k),e=f(p.b),fin=Math.min(e.limite,p.fin);
        const curva=serie(fin,b=>f(Math.min(b,fin)).senal,240);
        const diferencia=serie(fin,b=>{const s=f(Math.min(b,fin));return s.senal-s.gauss;},240);
        return {datos:[["Gaussiana",pct(e.gauss)],["DKI",e.senal===null?"Fuera de rango":pct(e.senal)],
            ["b de giro",p.k?num(e.limite,0)+" s/mm²":"Sin giro"]],
            vistas:[grafica("S/S₀ · b (s/mm²)",[0,p.fin],[0,1],[["Gaussiana",serie(p.fin,b=>f(b).gauss)],["DKI",curva]],p.b),
                grafica("DKI menos gaussiana · b (s/mm²)",[0,p.fin],[0,.4],[["Diferencia",diferencia]],p.b)],
            pista:p.fin>fin?"El gráfico interrumpe DKI al alcanzar bDK = 3. La expansión puede perder precisión antes.":
                "El término de curtosis modifica el logaritmo de la señal. La coincidencia con K = 0 es exacta."};
    }
});
