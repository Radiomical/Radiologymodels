import { montar, grafica, serie, num, pct } from "./panel.js";
import { transito } from "../fisica/transito.js";

montar("transito",{
    controles:{flujo:["CBF","ml/100 g/min",10,120,1,50],volumen:["CBV","ml/100 g",1,8,.1,4],
        t:["Tiempo","s",0,60,.01,4.8]},animar:"t",
    acciones:{"Ir al MTT":p=>({t:transito(p.flujo,p.volumen,0).mtt}),"CBF de 50":()=>({flujo:50}),"CBF de 100":()=>({flujo:100})},
    reto:"Compara ambos flujos a volumen constante. Ve al MTT en cada caso y observa qué fracción del trazador inicial permanece.",
    modelo:["El principio del volumen central relaciona MTT = 60 · CBV / CBF. El factor 60 convierte minutos a segundos. El volumen acumulado que ha atravesado el tejido es CBF · t/60.",
        "Solo para ilustrar la salida del trazador se añade un compartimento bien mezclado con residuo R(t) = exp(−t/MTT). A un MTT queda el 36,8 % en este modelo. La relación del volumen central por sí sola no determina la forma del residuo."],
    calcular(p){
        const e=transito(p.flujo,p.volumen,p.t);
        return {datos:[["Tránsito medio",num(e.mtt,2)+" s"],["Trazador restante",pct(e.fraccion)],["Paso acumulado",num(e.pasado,2)+" ml/100 g"]],
            vistas:[grafica("MTT (s) · flujo (ml/100 g/min)",[10,120],[0,6*p.volumen],[["Volumen fijo",serie(120,f=>transito(f,p.volumen,0).mtt,220,10)]],p.flujo),
                grafica("Fracción restante · tiempo (s)",[0,60],[0,1],[["Residuo",serie(60,t=>Math.exp(-t/e.mtt),600)]],p.t)],
            pista:"En "+num(e.mtt,2)+" s atraviesa el tejido un volumen equivalente a "+num(p.volumen)+" ml/100 g. El trazador inicial se mezcla con la sangre entrante."};
    }
});
