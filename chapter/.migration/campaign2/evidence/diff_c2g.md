# Diff vs baseline (campaign 2)
candidate: campaign2/staging/c2g.docx
blocks baseline 260, candidate 260, identical 257

## replace (baseline block 54 / candidate 54)
  replace: ' and focal-family analyses in Section\xa06 examine how sensitive' -> ' and focal-family analyses in Experimental Results examine how '
  replace: 'nd focal-family analyses in Section\xa06 examine how sensitive t' -> ' focal-family analyses in Experimental Results examine how sensit'
  replace: ' focal-family analyses in Section\xa06 examine how sensitive the exp' -> '-family analyses in Experimental Results examine how sensitive the exp'
## replace (baseline block 57 / candidate 57)
  insert: '<sub>za,s,c(x)><sub>τa,s,c(α)}|<subsup>Ts,cg|.}\t(1)' -> '<sub>za,s,c(x)><sub>τa,s,c(α)}<d><begChr:|><endChr:|><subsup>Ts,cg.}\t(1'
  insert: 'sub>za,s,c(x)><sub>τa,s,c(α)}|<subsup>Ts,cg|.}\t(1)' -> 'x)><sub>τa,s,c(α)}<d><begChr:|><endChr:|><subsup>Ts,cg.}\t(1)'
  delete: '><sub>τa,s,c(α)}|<subsup>Ts,cg|.}\t(1)' -> 'gChr:|><endChr:|><subsup>Ts,cg.}\t(1)'
## insert (baseline block - / candidate 140)
  baseline=null
  candidate={"i": 140, "k": "p", "style": "", "text": "Against equivalent models trained locally, FedAvg with peers improved recall over all unseen examples in the federation by +13.46 pp, and recall over all unseen examples in the target client domains by +3.26 pp. Recall over nonhidden examples in the target 
## delete (baseline block 143 / candidate -)
  baseline={"i": 143, "k": "p", "style": "", "text": "Against equivalent models trained locally, FedAvg with peers improved recall over all unseen examples in the federation by +13.46 pp, and recall over all unseen examples in the target client domains by +3.26 pp. Recall over nonhidden examples in the target 
  candidate=null

media identical: True (9 files)
