#!/bin/bash
# es_all.sh : two at a time
. "$(dirname "$0")/env.sh"; cd $S
T=${T:-70}
run(){ nice -n 5 timeout 300 $PY $A/tests/es.py "$1" "$2" $T "$3" "$4" ${5:--} 2>&1 | grep -v -i "warn\|pkg_res\|INFO" > log/es.$2.log; }
export -f run; export T PY S A
cat <<'L' | xargs -P 2 -d '\n' -I{} bash -c 'IFS="|" read m n w b f <<< "{}"; run "$m" "$n" "$w" "$b" "$f"'
sfx_guns|hit_dirt|Thump=1,Thunk=.6,Whack=.4,Plop=.2|Fart,Explosion,Silence,Knock,Door
sfx_guns|hit_body|Slap=.7,Whack=1,Thump=1|Door,Knock,Fart,Explosion,Gunshot,Silence,Hammer
sfx_melee|punch_heavy|Slap=.6,Whack=1,Thump=1,Thunk=.3|Door,Knock,Fart,Gunshot,Silence,Hammer
sfx_melee|kick|Slap=.3,Whack=.8,Thump=1,Thunk=.6|Door,Knock,Fart,Gunshot,Silence,Hammer
sfx_melee|block|Slap=1,Whack=.8,Thump=.3|Cap gun,Knock,Fart,Gunshot,Silence,Hands
sfx_melee|body_slam|Thump=1,Slam=.8,Thunk=.5,Smash=.4,Whack=.3|Fart,Gunshot,Silence,Knock
sfx_melee|bat_hit|Whack=1,Wood=.5,Slap=.3,Thunk=.3,Crack=.3|Fart,Silence,Door,Knock
sfx_melee|plastic_hit|Thunk=.6,Whack=.6,Clatter=.7,Smash=.6,Bouncing=.3|Fart,Silence,Speech,Snoring
sfx_melee|cardboard|Crumpling=1,Crushing=.6,Crunch=.6,Rustle=.3,Thump=.4,Shuffling cards=.3|Explosion,Fireworks,Cap gun,Fart
sfx_guns|shot_shotgun|Gunshot=1,Explosion=.3,Boom=.4,Artillery fire=.3|Door,Knock,Silence,Hammer
sfx_guns|shot_marksman|Gunshot=1,Explosion=.3,Boom=.3,Artillery fire=.3|Door,Knock,Silence,Speech
sfx_guns|shot_rifle|Gunshot=1,Explosion=.3,Machine gun=.2|Door,Knock,Silence,Hammer
sfx_guns|shot_pistol|Gunshot=1,Explosion=.2,Cap gun=.2|Door,Knock,Silence,Hammer
sfx_guns|shot_smg|Gunshot=.7,Machine gun=1,Fusillade=.4|Door,Knock,Silence,Jackhammer
sfx_guns|hit_wood|Wood=1,Splinter=1,Crack=1,Chop=.5,Whack=.3|Fart,Cap gun,Telephone,Silence
L
echo done
