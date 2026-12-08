import { montar, grafica, serie, pct, imagen } from "./panel.js";
import { senal } from "../fisica/contraste.js";

montar("contraste", {
    controles:{
        tr:["TR","ms",300,6000,50,500],te:["TE","ms",5,200,5,15],
        ta:["T1 de A","ms",200,3000,10,600],tb:["T1 de B","ms",200,3000,10,1400],
        ua:["T2 de A","ms",10,300,5,60],ub:["T2 de B","ms",10,300,5,120],
        a:["Densidad A","",0,1,.05,.9],b:["Densidad B","",0,1,.05,1]
    },
    acciones:{"TR corto · TE corto":()=>({tr:500,te:15}),"TR largo · TE largo":()=>({tr:4500,te:100}),
        "TR largo · TE corto":()=>({tr:5500,te:5}),"Igualar tejidos":p=>({tb:p.ta,ub:p.ua,b:p.a})},
    reto:"Alterna las tres combinaciones de TR y TE. Busca una inversión de brillo entre A y B. Iguala los tejidos y comprueba la diferencia.",
    modelo:[
        "Aproximación didáctica de eco de espín. S = ρ [1 − exp(−TR/T1)] exp(−TE/T2). Todos los tiempos se expresan en ms. Se omiten el ruido, el perfil de bobina y los efectos del tren de pulsos.",
        "Los parches usan una ventana fija de 0 a 1. La diferencia A − B se presenta en puntos porcentuales de la escala completa. Un tejido brillante puede tener poco contraste con su vecino."
    ],
    calcular(p) {
        const a = t=>senal(p.tr,t,p.ta,p.ua,p.a), b = t=>senal(p.tr,t,p.tb,p.ub,p.b);
        const sa = a(p.te), sb = b(p.te);
        const parches = Array.from({length:200*106},(_,i)=>i%200<100 ? sa : sb);
        return {datos:[["Señal A",pct(sa)],["Señal B",pct(sb)],["A − B",pct(sa-sb).replace(" %"," pp")]],
            vistas:[imagen("A a la izquierda · B a la derecha",parches,200,"Escala fija de intensidad",106),
                grafica("Señal relativa · TE (ms)",[0,200],[0,1],[["A",serie(200,a)],["B",serie(200,b)]],p.te)],
            pista:Math.abs(sa-sb)<1e-6 ? "Los dos parches tienen la misma intensidad." :
                "El tejido "+(sa>sb ? "A" : "B")+" es más brillante. Las curvas muestran el efecto de variar TE manteniendo el TR elegido."};
    }
});
