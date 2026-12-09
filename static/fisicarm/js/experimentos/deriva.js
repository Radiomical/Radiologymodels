import { montar, grafica, num, pct } from "./panel.js";
import { alinear } from "../fisica/deriva.js";

montar("deriva",{
    controles:{hz:["Deriva total","Hz",0,50,1,16],grados:["Variación de fase","°",0,360,5,120],
        n:["Repeticiones","",2,32,1,12],correccion:["Corrección","",0,3,1,3,{0:"Ninguna",1:"Solo frecuencia",2:"Solo fase",3:"Frecuencia y fase"}]},
    acciones:{"Sin deriva":()=>({hz:0,grados:0}),"Solo frecuencia":()=>({hz:20,grados:0,correccion:1}),
        "Desfase y deriva":()=>({hz:16,grados:150,correccion:1}),"Alinear ambas":()=>({correccion:3})},
    reto:"Introduce desfase y deriva. Corrige primero la frecuencia y luego ambas magnitudes. ¿Cuándo vuelve a coincidir el espectro con la referencia?",
    modelo:["Cada adquisición de 256 muestras a 512 Hz contiene dos tonos complejos de +24 y −38 Hz. Se aplica una rotación exp[i(2πΔf t + φ)] distinta a cada repetición. Los extremos están separados por los valores totales indicados.",
        "Se aplica el giro inverso de frecuencia, fase o ambos antes del promedio complejo. Se representa |FFT|/256 en la región central y el error RMS del FID complejo respecto al original.",
        "Los desplazamientos son conocidos y no hay ruido ni movimiento. La corrección demuestra la compensación ideal. No estima desplazamientos a partir de espectros medidos."],
    calcular(p){
        const e=alinear(p), nombres=["Referencia","Sin corregir","Corregida"];
        const series=[e.ref,e.cruda,e.corregida].map((s,i)=>[nombres[i],Array.from(s[0].slice(0,65),(v,j)=>[j*1000/512,v])]);
        return {datos:[["Pico sin corregir",pct(e.picos[1]/e.picos[0])],["Pico corregido",pct(e.picos[2]/e.picos[0])],["Error RMS",num(e.error,5)]],
            vistas:[grafica("Parte real · tiempo (ms)",[0,125],[-1.6,1.6],series),
                grafica("Magnitud · frecuencia (Hz)",[-100,100],[0,.24],e.espectros.map((s,i)=>[nombres[i],s]))],
            pista:"Picos relativos al máximo de referencia. "+(e.error<1e-10?"El promedio corregido coincide con la referencia. Las curvas se superponen.":"Persiste una diferencia tras la corrección seleccionada.")};
    }
});
