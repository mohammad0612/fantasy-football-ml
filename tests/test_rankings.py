import polars as pl
from fantasy.league_config import LeagueConfig
from fantasy.vbd import add_vbd

def test_ordinal_ranks():
    l=LeagueConfig(1,{"QB":1,"RB":0,"WR":0,"TE":0,"FLEX":0,"SUPERFLEX":0})
    f=pl.DataFrame({"player_id":["a","b"],"position":["QB","QB"],"expected_points":[100.,90.],"points_p10":[80.,70.],"points_p25":[90.,80.],"points_p50":[100.,90.],"points_p75":[110.,100.],"points_p90":[120.,110.]})
    out,_=add_vbd(f,l); assert out["VBD_rank"].to_list()==[1,2]
