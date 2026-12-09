import { montar, grafica, serie, num } from "./panel.js";

/** Los puntos son observaciones. Las líneas se recalculan para el candidato seleccionado. */
export function panelAjuste(clave,ajuste,opciones) {
    const {nombre,eje,fin,dominio,real,candidato,modelo}=opciones;
    const [min,max,paso]=dominio;
    const controles={
        candidato:[nombre+" candidato","ms",min,max,paso,candidato],
        real:[nombre+" generador","ms",min,max,paso,real],
        ruido:["Perturbación","",0,.1,.005,0],
        vista:["Segunda gráfica","",0,1,1,0,{0:"Error cuadrático medio",1:"Residuos por medida"}]
    };
    if(eje==="TI") controles.modo=["Señal","",0,1,1,0,{0:"Con signo",1:"Magnitud"}];
    montar(clave,{
        controles,
        acciones:{"Buscar mínimo":p=>({candidato:ajuste(p).mejor}),"Ver residuos":()=>({vista:1}),
            "Medidas perturbadas":()=>({ruido:.06}),"Sin perturbación":()=>({ruido:0})},
        reto:"Ajusta el valor candidato hasta acercarte a las medidas. Busca el mínimo y compara los residuos antes y después de perturbar los datos.",
        modelo:[modelo,"Se fija la amplitud inicial. El residuo es la medida menos la predicción. El error cuadrático medio (ECM) es la media de los residuos al cuadrado. Se prueban candidatos de "+min+" a "+max+" ms en pasos de "+paso+" ms.",
            "La perturbación es una secuencia sinusoidal reproducible que se suma a la señal antes de tomar la magnitud. No representa una distribución de ruido clínico."],
        calcular(p){
            const e=ajuste(p);
            const curva=serie(fin,e.curva,400);
            if(p.modo) curva.push([Math.LN2*p.candidato,0]);
            curva.sort((a,b)=>a[0]-b[0]);
            const limite=Math.max(.04,Math.ceil(25*Math.max(...e.errores.map(v=>v[1])))/25);
            const amplitud=Math.max(.1,Math.ceil(10*Math.max(...e.residuos.map(v=>Math.abs(v[1]))))/10);
            const segunda=p.vista ? grafica("Residuo · "+eje+" (ms)",[0,fin],[-amplitud,amplitud],[["Medida − modelo",e.residuos,true]]) :
                grafica("ECM · "+nombre+" candidato (ms)",[min,max],[0,limite],[["Error",e.errores]],p.candidato);
            return {datos:[["Candidato",p.candidato+" ms"],["Mejor ajuste",e.mejor+" ms"],["ECM actual",num(e.ecm,6)]],
                vistas:[grafica("Señal relativa · "+eje+" (ms)",[0,fin],[eje==="TI"&&!p.modo?-1.2:-.12,1.2],
                    [["Modelo",curva],["Medidas",e.medidas,true]]),segunda],
                pista:e.medidas.length+" medidas · diferencia entre el ajuste y el valor generador "+(e.mejor-p.real)+" ms. "+
                    (p.modo?"La magnitud pliega la rama negativa sobre la positiva.":"Las medidas se mantienen fijas al mover el candidato.")};
        }
    });
}
