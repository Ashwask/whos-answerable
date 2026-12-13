UA="whos-answerable-civic/0.1 (transparency research)"
g(){ mkdir -p "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/orgs/data/$1"; curl -sSfL --retry 3 -A "$UA" "https://raw.githubusercontent.com/$2" -o "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/orgs/data/$1/$3" && echo "ok $1/$3" || echo "FAIL $2"; sleep 1.1; }
g prs_via_vonter "Vonter/india-representatives-activity/main/csv/Lok%20Sabha.csv" lok_sabha_15_18_summary.csv
g prs_via_vonter "Vonter/india-representatives-activity/main/csv/Lok%20Sabha/18th.csv" lok_sabha_18_summary.csv
g prs_via_vonter "Vonter/india-representatives-activity/main/json/Lok%20Sabha/18th.json" lok_sabha_18_full.json
g prs_via_vonter "Vonter/india-representatives-activity/main/activity/Questions/Lok%20Sabha/18th.csv" lok_sabha_18_questions.csv
g prs_via_vonter "Vonter/india-representatives-activity/main/LICENSE" LICENSE_ODbL.txt
g mplads_via_vonter "Vonter/india-mplads-works/main/csv/MPLADS.csv" MPLADS_works.csv
g ias_via_vonter "Vonter/india-ias-officers/main/data/partial/officers.parquet" officers.parquet
g ias_via_vonter "Vonter/india-ias-officers/main/data/partial/experience.parquet" experience.parquet
g ias_via_vonter "Vonter/india-ias-officers/main/DATA.md" DATA.md
g civicdatalab_assam "civicdatalab/assam-tenders-data/main/data/ProcessedData/ocds-mapped-data/current/ocds_mapped_data.json.zip" ocds_mapped_data_current.json.zip
g civicdatalab_assam "civicdatalab/assam-tenders-data/main/data/ProcessedData/ocds-mapped-data/README.md" README_ocds.md
g civicdatalab_assam "civicdatalab/assam-tenders-data/main/data/LICENSE.md" LICENSE_ODbL.md
g tcpd_ulb "tcpd/Urban_Local_Body/main/tcpd_casi_ulb_v1.1.csv" tcpd_casi_ulb_v1.1.csv
g tcpd_ulb "tcpd/Urban_Local_Body/main/TCPD_CASI_ULB_Codebook_v1.1.pdf" TCPD_CASI_ULB_Codebook_v1.1.pdf
g tcpd_ulb "tcpd/Urban_Local_Body/main/README.md" README_terms.md
g datameet_msd "datameet/Municipal_Spatial_Data/master/Readme.md" Readme.md
echo ALLDONE
