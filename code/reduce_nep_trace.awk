# Per site and 30-minute slot: sum of CPU use x cores, sum of cores, number of records.
# Records of VMs missing from VM.csv and records with a CPU rate outside [0, 1] are dropped and counted.
BEGIN{FS=","; while((getline l < "Full_trace/VM.csv")>0){split(l,a,",");c[a[1]]=a[7]}}
NR>1{tot++; w=c[$1]; if(!(w>0)) miss++; else if($3<0||$3>1) bad++; else {k=$2","int($4/1800); u[k]+=$3*w; q[k]+=w; n[k]++}}
END{for(k in n)print k","u[k]","q[k]","n[k]; print "records",tot,"unknown VM",miss,"rate outside [0,1]",bad>"/dev/stderr"}
