export PARAMS="commsRadius distanceNoise turnRate speed speedVariation"

export commsRadius="50"
export distanceNoise="20"
export turnRate="45"
export speed="9"
export speedVariation="2"

KILOMBO_ORIGINAL="kilombo-original.json"
KILOMBO="kilombo.json"

zipit() {
	agg=$1
	config=`cat $KILOMBO_ORIGINAL`

	local counter=1

	for KEY in $PARAMS; do
		VALUE=$(echo $agg | awk "{print \$$counter}")

		config=$(echo $config | jq ".${KEY} = $VALUE")

		counter=$((counter+1))
	done

 
    let p1=0
    let p2=0
    let q1=8000
    let q2=8000
    let l=40

	#for l in 90
	#do
    
    for n in  25
    do
        num=$n
        for((i=0;i<21;i++));
            do
            
                for ((j=0; j<5000;j++));
                do
                let k=j
                
                let seed=$RANDOM+1
                let ind_seed=$((1 + $RANDOM % 200))
				#sed -i '' 's/#define N .*/#define N $num/g' bees_model=4.h
				#sed -i "s/#define PRIORI_ONE .*/#define PRIORI_ONE $p1/g" bees_model=4.h
				#sed -i "s/#define PRIORI_TWO .*/#define PRIORI_TWO $p2/g" bees_model=4.h
				sed -i "s/#define LAMBDA .*/#define LAMBDA $l/g" bees_model=4.h
                sed -i "s/#define IND_SEED .*/#define IND_SEED $ind_seed/g" bees_model=4.h
                sed -i "s/#define QUALITY_ONE .*/#define QUALITY_ONE $q1/g" bees_model=4.h
                sed -i "s/#define QUALITY_TWO .*/#define QUALITY_TWO $q2/g" bees_model=4.h

                ndig=$(printf "%03d" $num)
                q1dig=$(printf "%06d" $q1)
                q2dig=$(printf "%06d" $q2)
                kdig=$(printf "%03d" $k)

                aggtr=$(echo $agg | tr ' ' '-')

				echo $config \
					| jq ".nBots = $num" \
				    | jq ".randSeed = $seed" \
				    | jq ".stateFileName = \"bees_model=4_N=$ndig-deltat=00800-lambda=$l-q1=$q1dig-q2=$q2dig-p1=$p1-p2=$p2-t=$simtime-seed=$seed-indseed=$ind_seed-rep=$kdig-speed=9_msuccess=1_LIST_sl=0.0103-$aggtr.json\"" \
				    >kilombo.json

				make 
				./bees_model=4
				rm *.o
				rm ./bees_model=4
            done
        l=$((l+1))
        done
    done
	#Rscript convertJSONtoCSVindstats.R

}

combine() {
	local varray="$1"
	local agg="$2"

	if [ -z "$varray" ]; then
	   zipit "$agg"
	   return 0
	fi

	local head=`echo $varray | awk '{print $1}'`
	local tail=`echo $varray | sed "s/$head//"`

	for v in ${!head}; do
		combine "$tail" "$agg $v"
	done
}

combine "$PARAMS" ""
