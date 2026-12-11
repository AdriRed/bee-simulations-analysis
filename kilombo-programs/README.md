## Ejecutar el modelo

Para ejecutar el modelo de abejas en kilombo, hay que modificar parámetros y ejecutar el archivo de configuración de bash:

```bash
./kilombo_loop.sh 
```
En este archivo puedes modificar parámetros de *kilombo.json* y parámetros dentro del archivo *bees_model=4.h* y ejecutar en loop:
- Lambda
- Número de bots 
- Número de repeticiones 


Al final obtienes los datos de cada ejecución en formato .json 

Si quieres convertirlos a .csv, puedes descomentar la línea : 

```bash
Rscript convertJSONtoCSVindstats.R
```
Para que el script funcione, hay que descargar de R varias librerías: 

```R
install.packages("jsonlite")
install.packages("tidyr")
install.packages("dplyr")
install.packages("ggplot2")
install.packages("stringr")
```



### NOTA: No olvides cambia en Makefile el path a la kilolib 



## Cambiar condiciones iniciales: 

Dentro del archivo *bees_model=4.c*, en setup() puedes modificar las probabilidades de bailar por un sitio al inicio de la simulación:

```c
 /* MODIFIY THE PROBABILITY OF INITIAL DANCING FOR A SITE*/
  mydata->irand = rand_soft() % 3;
  if(mydata->irand == 0){

    random_walk();
    
  	mydata->dancing = NEST_ONE;
    mydata->d = QUALITY_ONE + 1;
    mydata->dance_time = mydata->d;
    mydata->d = mydata->d-1;
    set_color(RGB(0,1,0));
  }
  if(mydata->irand == 1){
    random_walk();
    mydata->dancing = NEST_TWO;
    mydata->d = QUALITY_TWO + 1;
    mydata->dance_time = mydata->d;
    mydata->d = mydata->d-1;
    set_color(RGB(0,0,1));
  }
  if(mydata->irand == 2){
  /* Bots that are not dancing are inmovil */
  	//random_walk();
    mydata->dancing = NO_DANCE;
    mydata->d = 0;
    mydata->dance_time = 0;
    set_color(RGB(1,0,0));

  }
```




