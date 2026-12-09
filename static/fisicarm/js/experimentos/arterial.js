import { montar, grafica, num } from "./panel.js";
import { arterial } from "../fisica/arterial.js";

montar("arterial",{
    controles:{flujo:["CBF","ml/100 g/min",10,120,5,50],mtt:["MTT","s",1,12,.5,5],retraso:["Retraso","s",0,10,.25,2],
        disp:["Dispersión","s",0,6,.25,1.5],impulso:["Entrada","",0,1,1,0,{0:"Bolo sintético",1:"Impulso unitario"}]},
    acciones:{"Impulso ideal":()=>({impulso:1,retraso:0,disp:0}),"Sin dispersión":()=>({disp:0}),"Bolo retrasado":()=>({impulso:0,retraso:6,disp:2})},
    reto:"Usa el impulso ideal y compara el residuo con la curva tisular. Después introduce retraso y dispersión sin modificar el tránsito del tejido.",
    modelo:["La entrada arterial (AIF) tiene área unidad. Se retrasa y se convoluciona con un núcleo exponencial de área unidad para representar el transporte hasta el tejido. Paso de 0,25 s.",
        "R(t) = exp(−t/MTT). La curva tisular es (CBF/60) · (AIF local ∗ R), donde ∗ indica convolución causal. Con un impulso unitario sin transporte se obtiene R escalado por el flujo en segundos.",
        "Se muestra el problema directo en unidades relativas, sin ruido, fuga ni deconvolución. El tiempo al máximo puede cambiar aunque el MTT permanezca constante. La ventana termina a los 60 s."],
    calcular(p){
        const e=arterial(p), pts=a=>a.map((v,i)=>[e.tiempos[i],v]);
        const max=Math.max(...e.tejido), t=e.tiempos[e.tejido.indexOf(max)];
        return {datos:[["Pico tisular",num(max,3)],["Tiempo al pico",num(t,2)+" s"],["MTT",num(p.mtt)+" s"]],
            vistas:[grafica("Concentración arterial · t (s)",[0,60],[0,p.impulso?4:.24],[["Entrada",pts(e.entrada)],["Local",pts(e.local)]]),
                grafica("Residuo y tejido · t (s)",[0,60],[0,Math.max(1,p.flujo/60)],[["Residuo",pts(e.residuo)],["Tejido",pts(e.tejido)]],t)],
            pista:"Flujo por segundo "+num(p.flujo/60,3)+" ml/100 g/s. La marca señala el máximo tisular. Las dos gráficas usan escalas diferentes."};
    }
});
