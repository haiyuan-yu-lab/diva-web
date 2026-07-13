python manage.py load_protein \
    --protein_data_dir ./static/data/uniprot \
    --variant_files ./static/data/training_vars_pred.csv ./static/data/vus_pred_info.csv

python manage.py load_variants \
    --disease_info_file ./static/data/vocab/dis_vocab_desc_all.csv \
    --mondo_cache ./static/data/vocab/mondo_parsed_dict_v1.json \
    --known_variants ./static/data/training_vars_pred.csv \
    --var_pred_pickle ./static/data/var_final_topk_dis_res_dict.pkl \
    --var_kde_cache ./static/data/dis_var_z_kde_xy_list.pkl \
    --vus_file ./static/data/vus_pred_info.csv \
    --vus_pred_pickle ./static/data/vus_topk_dis_res_dict.pkl \
    --vus_kde_cache ./static/data/dis_vus_z_kde_xy_list.pkl

# Debug

# python manage.py load_protein \
#     --protein_data_dir ./static/data/uniprot \
#     --variant_files ./static/data/training_vars_pred.csv ./static/data/sample/2607/vus_pred_sample.csv

# python manage.py load_variants \
#     --disease_info_file ./static/data/vocab/dis_vocab_desc_all.csv \
#     --mondo_cache ./static/data/vocab/mondo_parsed_dict.json \
#     --known_variants ./static/data/training_vars_pred.csv \
#     --var_pred_pickle ./static/data/sample/2607/var_sample20k_topk_dis_res_dict.pkl \
#     --var_kde_cache ./static/data/sample/2607/dis_var_z_kde_xy_list_sample10k.pkl \
#     --vus_file ./static/data/sample/2607/vus_pred_sample.csv \
#     --vus_pred_pickle ./static/data/sample/2607/sample_vus_topk_dis_res_dict.pkl \
#     --vus_kde_cache ./static/data/sample/2607/dis_vus_z_kde_xy_list.pkl \
