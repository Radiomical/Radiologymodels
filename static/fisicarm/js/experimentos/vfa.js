import { montar, grafica, serie, num } from "./panel.js";
import { gre, vfa } from "../fisica/vfa.js";

montar("vfa",{
    controles:{a:["Primer ángulo","°",1,35,1,4],b:["Segundo ángulo","°",1,35,1,18],
        tr:["TR","ms",3,40,1,15],t1:["T1 generador","ms",300,2500,10,1000],
        escala:["Factor B₁","",.65,1.35,.01,.8],corregir:["Ángulos del ajuste","",0,1,1,0,{0:"Nominales",1:"Efectivos conocidos"}]},
    acciones:{"B₁ ideal":()=>({escala:1}),"Subexcitación":()=>({escala:.8,corregir:0}),
        "Corregir B₁":()=>({corregir:1}),"Igualar ángulos":p=>({b:p.a})},
    reto:"Compara el T1 estimado con los ángulos nominales y con los efectivos. Iguala luego los dos ángulos y observa por qué deja de haber una pendiente única.",
    modelo:["Modelo GRE estacionario con spoiling ideal. E₁ = exp(−TR/T1). S = (1 − E₁) sen α / (1 − E₁ cos α). El ángulo real es el nominal multiplicado por el factor B₁.",
        "Se representan y = S/sen α frente a x = S/tan α. La pendiente de la recta entre los dos puntos estima E₁. T1 = −TR/ln E₁ requiere una pendiente entre cero y uno.",
        "La corrección conoce el B₁ sintético. Se omiten ruido, movimiento e imperfecciones del spoiling. Dos ángulos muy próximos son sensibles a errores."],
    calcular(p){
        const e=vfa(p),pares=e.medidas.map(v=>[v.x,v.y]).sort((a,b)=>a[0]-b[0]);
        const puntos=e.medidas.map(v=>[v.angulo,v.s]);
        const curva=serie(36,a=>gre(a*p.escala,p.tr,p.t1));
        const techo=Math.max(.04,Math.ceil(Math.max(...curva.map(v=>v[1]))*25)/25);
        return {datos:[["T1 generador",p.t1+" ms"],["Estimación",e.estimado===null?"Sin ajuste":num(e.estimado)+" ms"],
            ["Sesgo",e.estimado===null?"—":num(100*(e.estimado/p.t1-1))+" %"]],
            vistas:[grafica("Señal · ángulo nominal (°)",[0,36],[0,techo],[["GRE",curva],["Medidas",puntos,true]]),
                grafica("S/sen α frente a S/tan α",[0,1.4],[0,1.4],[["Recta",pares],["Puntos",pares,true]])],
            pista:e.estimado===null?"No se puede calcular T1 con esta pareja. Elige dos ángulos diferentes.":
                "Ángulos efectivos "+num(p.a*p.escala,2)+"° y "+num(p.b*p.escala,2)+"° · pendiente "+num(e.pendiente,6)+"."};
    }
});
