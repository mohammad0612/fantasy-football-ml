import polars as pl
from fantasy.league_config import LeagueConfig
from fantasy.vbd import replacement_levels

def test_flex_is_projected_not_equal():
    l=LeagueConfig(10,{"QB":1,"RB":2,"WR":2,"TE":1,"FLEX":2,"SUPERFLEX":0})
    rows=[]
    for p,n in [("QB",30),("RB",50),("WR",60),("TE",30)]: rows += [{"player_id":f"{p}{i}","position":p,"expected_points":300-i} for i in range(n)]
    r,_,counts=replacement_levels(pl.DataFrame(rows),l); assert sum(counts.values())==80; assert all(v>0 for v in r.values())
