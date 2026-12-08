import { montar, grafica, reloj, num } from "./panel.js";
import { codificar } from "../fisica/gradiente.js";

montar("gradiente", {
    controles:{
        g:["Gradiente","mT/m",-10,10,.5,2],d:["Duración","ms",.5,4,.5,2],
        espera:["Espera","ms",0,4,.5,2],t:["Instante","ms",0,12,.01,2.5],
        compensar:["Segundo lóbulo","",0,1,1,1,{0:"Sin compensación",1:"Área opuesta"}]
    },
    animar:"t",
    acciones:{"Durante el pulso":p=>({t:p.d/2}),"En espera":p=>({espera:p.espera||2,t:p.d+(p.espera||2)/2}),
        "Compensar":p=>({compensar:1,t:2*p.d+p.espera}),"Invertir G":p=>({g:-p.g})},
    reto:"Compara «Durante el pulso» y «En espera». ¿Por qué se mantiene la separación angular al apagar G? Prueba el lóbulo de área opuesta.",
    modelo:[
        "Los tres grupos en −10, 0 y +10 mm empiezan en fase. Se elimina el giro común de Larmor. Δf = (γ/2π) Gx y φ = 2π ∫ Δf dt, con γ/2π = 42,58 MHz/T.",
        "Se usan gradientes rectangulares, posiciones fijas y ausencia de relajación. Los cambios de frecuencia son instantáneos en los bordes. Los vectores muestran las fases módulo 360° y pueden superponerse."
    ],
    calcular(p) {
        const {g,d,espera,t,compensar} = p, q = d+espera;
        const grupos = [-10,0,10].map(x=>codificar(p,t,x)), e=grupos[2];
        const pts = [[0,0],[0,g],[d,g],[d,0],[q,0]];
        if (compensar) pts.push([q,-g],[q+d,-g],[q+d,0]);
        pts.push([12,0]);
        return {datos:[["Área (mT/m)·ms",num(e.area,3)],["Δf a +10 mm",num(e.frecuencia,2)+" Hz"],["Fase a +10 mm",num(e.fase*180/Math.PI)+"°"]],
            vistas:[grafica("Gradiente (mT/m) · tiempo (ms)",[0,12],[-10,10],[["G",pts]],t),
                reloj("Fase en el plano transversal",grupos.map(v=>[Math.cos(v.fase),Math.sin(v.fase)]),["x","y"],"Verde −10 mm · violeta 0 · naranja +10 mm")],
            pista:"En −10 mm la frecuencia relativa es "+num(grupos[0].frecuencia,2)+" Hz y la fase "+num(-e.fase*180/Math.PI)+"°. En el centro ambas valen cero."};
    }
});
