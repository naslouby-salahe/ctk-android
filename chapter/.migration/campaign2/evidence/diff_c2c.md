# Diff vs baseline (campaign 2)
candidate: campaign2/staging/c2c.docx
blocks baseline 260, candidate 260, identical 255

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
## insert (baseline block - / candidate 154)
  baseline=null
  candidate={"i": 154, "k": "p", "style": "Heading2", "text": "Exact Peer Exposure Dose"}
## insert (baseline block - / candidate 155)
  baseline=null
  candidate={"i": 155, "k": "p", "style": "", "text": "In the prospective exact-dose study, the number of examples from a given family to be included in each of the peers’ lists was varied. Specifically, 0, 10, 25, 50, 100 or 200 total examples across all peers were allowed. The target’s list contains no exampl
## delete (baseline block 157 / candidate -)
  baseline={"i": 157, "k": "p", "style": "Heading2", "text": "Exact Peer Exposure Dose"}
  candidate=null
## delete (baseline block 158 / candidate -)
  baseline={"i": 158, "k": "p", "style": "", "text": "In the prospective exact-dose study, the number of examples from a given family to be included in each of the peers’ lists was varied. Specifically, 0, 10, 25, 50, 100 or 200 total examples across all peers were allowed. The target’s list contains no exampl
  candidate=null

media identical: True (9 files)
