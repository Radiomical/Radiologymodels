import { montar, imagen, num, pct } from "./panel.js";
import { reconstruir, lado } from "../fisica/espacio.js";

montar("espacio", {
    controles:{
        radio:["Radio de la máscara","ciclos/FOV",0,91,1,14],
        modo:["Muestras conservadas","",0,2,1,1,{0:"Todas",1:"Centro",2:"Periferia"}],
        tipo:["Patrón","",0,1,1,0,{0:"Discos y barras",1:"Franjas cruzadas"}]
    },
    acciones:{"Solo centro":()=>({modo:1,radio:10}),"Solo periferia":()=>({modo:2,radio:10}),
        "Todo el espacio k":()=>({modo:0}),"Aislar la media":()=>({modo:1,radio:0})},
    reto:"Elige franjas cruzadas y conserva el centro. Aumenta el radio de 3 a 4 y luego a 16. ¿Cuándo aparece cada dirección?",
    modelo:[
        "Una FFT bidimensional convierte 128 × 128 intensidades sintéticas en muestras complejas. El radio se mide en ciclos por campo de visión (FOV). La periferia excluye el borde que pertenece al disco central.",
        "Se sustituyen por cero las muestras descartadas y se aplica la transformada inversa. El mapa de k muestra log(1 + |K|) con escala fija. La reconstrucción usa la magnitud, con ventana de 0 a 1 y saturación de los valores superiores.",
        "La energía retenida es la fracción de la suma de |K|². El error cuadrático medio se presenta como raíz (RMSE) antes de recortar intensidades. Una máscara abrupta puede generar oscilaciones junto a los bordes."
    ],
    calcular(p) {
        const e = reconstruir(p);
        return {
            datos:[["Muestras",e.muestras+" / 16384"],["Energía retenida",pct(e.energia)],["Error RMSE",num(e.error,4)]],
            vistas:[imagen("Original",e.original,lado,"128 × 128"),imagen("Espacio k",e.mapa,lado,"Magnitud logarítmica"),
                imagen("Reconstrucción",e.resultado,lado,"Ventana fija de 0 a 1")],
            pista:p.modo === 0 ? "Se utilizan todas las frecuencias. El radio solo actúa al seleccionar centro o periferia." :
                "Conservas el "+pct(e.muestras/16384)+" de las muestras. "+(p.modo===1 ? "La media está incluida." : "Se ha eliminado la componente constante.")
        };
    }
});
