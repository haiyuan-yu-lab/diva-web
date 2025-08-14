# python manage.py load_protein \
#     --protein_data_dir ./static/data/uniprot \
#     --variant_files ./static/data/training_vars_pred.csv ./static/data/sample/vus_pred_sample.csv

python manage.py load_variants \
    --disease_info_file ./static/data/vocab/dis_vocab_desc_all.csv \
    --mondo_cache ./static/data/vocab/mondo_parsed_dict.json \
    --known_variants ./static/data/training_vars_pred.csv \
    --var_pred_pickle ./static/data/sample/var_sample20k_topk_dis_res_dict.pkl \
    --var_kde_cache ./static/data/sample/dis_var_kde_xy_list_sample10k.pkl \
    --vus_file ./static/data/sample/vus_pred_sample.csv \
    --vus_pred_pickle ./static/data/sample/sample_vus_topk_dis_res_dict.pkl \
    --vus_kde_cache ./static/data/sample/sample_dis_vus_kde_xy_list.pkl \
