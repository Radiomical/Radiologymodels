import { montar, grafica, num } from "./panel.js";
import { espectro } from "../fisica/espectro.js";

montar("espectro", {
    controles: {
        fa:["Frecuencia A","Hz",-240,240,2,-40], fb:["Frecuencia B","Hz",-240,240,2,80],
        aa:["Amplitud A","",0,1,.05,1], ab:["Amplitud B","",0,1,.05,.6],
        pa:["Fase A","°",-180,180,5,0], pb:["Fase B","°",-180,180,5,0],
        t2:["T2*","ms",10,500,5,80], ruido:["Ruido σ","",0,.25,.01,0],
        vista:["Señal temporal","",0,1,1,0,{0:"Suma compleja",1:"Componentes reales"}],
        tramo:["Ventana temporal","",0,1,1,0,{0:"Primeros 100 ms",1:"Adquisición completa"}],
        zoom:["Ventana espectral","",0,1,1,0,{0:"Banda completa",1:"Ampliar la región de los tonos"}]
    },
    acciones: {
        "Aislar A": () => ({aa:1,ab:0,ruido:0,vista:0}),
        "Picos próximos": () => ({fa:40,fb:48,aa:1,ab:1,pa:0,pb:0,t2:200,ruido:0,zoom:1}),
        "Cancelar tonos": () => ({fa:40,fb:40,aa:1,ab:1,pa:0,pb:180,ruido:0,vista:0})
    },
    reto:"Elige «Picos próximos» y reduce T2*. Después cancela los tonos y cambia solo una fase.",
    modelo:[
        "Dos tonos sintéticos. Cada contribución es A · exp(−t/T2*) · exp[i(2πft + φ)]. La fase inicial se convierte a radianes y t a segundos para el giro.",
        "La bobina recibe la suma compleja. La FFT utiliza siempre 512 muestras a 1024 Hz (0,9765625 ms entre muestras) durante 0,5 s. El paso espectral es 2 Hz. Se muestra |FFT|/512, sin ventana adicional ni relleno con ceros.",
        "La fase del pico se calcula con atan2 de las componentes imaginaria y real de la FFT. Aísla A y cambia su fase. En ausencia de ruido, la magnitud se conserva. Si se suman dos tonos, sus contribuciones pueden interferir en un mismo intervalo.",
        "La vista de componentes separa las partes reales antes de añadir ruido. σ es la desviación por cuadratura. La semilla fija facilita comparar ajustes. El pico más alto es un máximo muestreado y puede desplazarse por interferencia o ruido."
    ],
    calcular(p) {
        const e = espectro(p), fin = p.tramo ? 500 : 100;
        const puntos = a => a.slice(0,Math.floor(fin*e.fs/1000)+1).map((v,i)=>[1000*i/e.fs,v]);
        const trazos = p.vista ? [["Tono A",puntos(e.tonoA)],["Tono B",puntos(e.tonoB)]] :
            [["Real",puntos(e.real)],["Imaginaria",puntos(e.imag)]];
        const max = Math.max(1,...trazos.flatMap(([,s]) => s.map(([,v])=>Math.ceil(Math.abs(v)))));
        const sin = e.fasePico === null;
        // El zoom solo recorta la presentación. La FFT y sus intervalos no cambian.
        const inferior = p.zoom ? Math.min(p.fa,p.fb)-24 : -512;
        const superior = p.zoom ? Math.max(p.fa,p.fb)+24 : 512;
        const espectroVisible = e.magnitud.filter(([f])=>f>=inferior && f<=superior);
        const oculto = e.pico[0]<inferior || e.pico[0]>superior;
        return {
            datos:[["Pico dominante",sin ? "Sin señal" : e.pico[0]+" Hz"],["Fase del pico",sin ? "Indefinida" : num(e.fasePico)+"°"],
                ["Separación",p.aa*p.ab ? Math.abs(p.fa-p.fb)+" Hz" : "—"]],
            vistas:[grafica("Señal relativa · tiempo (ms)",[0,fin],[-max,max],trazos),
                grafica("Magnitud · frecuencia (Hz)",[inferior,superior],[0,Math.max(.04,Math.ceil(e.pico[1]*25)/25)],
                    [["Espectro",espectroVisible]],sin || oculto ? undefined : e.pico[0])],
            pista:sin ? "La suma es nula dentro de la precisión numérica." :
                "Paso de 2 Hz · Magnitud máxima "+num(e.pico[1],4)+". "+(oculto ? "El máximo global queda fuera de esta ventana." :
                    "La línea vertical señala el máximo de la FFT de la suma compleja.")
        };
    }
});
