import { montar, grafica, serie, num, pct } from "./panel.js";
import { estacionario, excitaciones } from "../fisica/ernst.js";

montar("ernst",{
    controles:{tr:["TR","ms",2,200,1,20],t1:["T1","ms",200,3000,10,900],
        angulo:["Ángulo","°",0,90,.01,35],n:["Pulso observado","",1,301,1,20],
        vista:["Intervalo de pulsos","",0,1,1,0,{0:"Primeros 41",1:"Tren completo (301)"}]},
    limites:p=>({n:p.vista?301:41}),
    animar:"n",
    acciones:{"Usar Ernst":p=>({angulo:estacionario(p.tr,p.t1,0).ernst}),"Giro de 90°":()=>({angulo:90}),"Primer pulso":()=>({n:1})},
    reto:"Compara el primer pulso de 90° con el estado estacionario. Usa Ernst y aumenta TR. ¿Sigue siendo óptimo el mismo ángulo?",
    modelo:["Tras cada pulso Mz se multiplica por cos α y luego se recupera durante TR. Con E₁ = exp(−TR/T1), antes de la siguiente excitación z′ = 1 − E₁ + E₁ z cos α. Se parte de z = 1.",
        "La señal relativa inmediata es z sen α. En equilibrio dinámico vale (1 − E₁) sen α / (1 − E₁ cos α). Su máximo está en α = arccos E₁. Un tren finito puede seguir lejos del límite.",
        "Se supone spoiling completo, pulsos instantáneos y TE ideal cero. Se maximiza la señal de un tejido a TR fijo, sin optimizar el contraste entre tejidos."],
    calcular(p){
        const fin=p.vista?301:41;
        const e=estacionario(p.tr,p.t1,p.angulo), s=excitaciones(p.tr,p.t1,p.angulo,fin);
        const optimo=estacionario(p.tr,p.t1,e.ernst).limite;
        return {datos:[["Ángulo de Ernst",num(e.ernst,2)+"°"],["Pulso "+p.n,pct(s[p.n-1])],["Estacionaria",pct(e.limite)]],
            vistas:[grafica("Señal · número de pulso",[1,fin],[0,1],[["Tren",s.map((v,i)=>[i+1,v])],["Límite",[[1,e.limite],[fin,e.limite]]]],p.n),
                grafica("Señal estacionaria · ángulo (°)",[0,90],[0,Math.ceil(optimo*100)/100],[["Estado estacionario",serie(90,a=>estacionario(p.tr,p.t1,a).limite,360)]],p.angulo)],
            pista:"Primer pulso "+pct(s[0])+" · máximo estacionario "+pct(optimo)+" a "+num(e.ernst,2)+"°. La segunda gráfica amplía la escala vertical."};
    }
});
