# Web application for disease-specific variant pathogenicity prediction

Source code for Django Web application, data is not included. Accessible at https://diva.yulab.org/

## Project Structure

- `server/` - Django server configurations
- `mainapp/` - Django app
- `nginx/` - Nginx config (useful in handling file downloads)
- `static/` - Static assets

## Data files
Prepare the required data files under `static/data`.

```
static/data/
├── var_topk_dis_res_dict.pkl
├── vus_topk_dis_res_dict.pkl
├── dis_var_z_kde_xy_list.pkl
├── dis_vus_z_kde_xy_list.pkl
├── training_vars_pred.csv
├── vus_pred_info.csv
├── uniprot
│   ├── uniprot_sprot_human_meta.txt
│   └── uniprot_trembl_human_meta.txt
└── vocab
    ├── dis_vocab_desc_all.csv
    └── mondo_parsed_dict.json
```

### Data format

* Top-K result dictionary
  * Files: `var_topk_dis_res_dict.pkl` and `vus_topk_dis_res_dict.pkl`
  * Format: a pickled Python dictionary keyed by `variant_id`
  * Each `variant_id` maps to a dictionary with the following fields:

    | Field | Type / shape | Description |
    | --- | --- | --- |
    | `topk_scores` | `numpy.ndarray`, shape `(100,)` | Predicted disease specificity scores for the top 100 disease predictions. |
    | `topk_indices` | `numpy.ndarray`, shape `(100,)` | Disease vocabulary indices corresponding to `topk_scores`. |
    | `label` | `numpy.int64`, scalar | Index of the known/assigned disease label for the variant. |
    | `topk_zscores` | `numpy.ndarray`, shape `(100,)` | Z-scores for the top 100 disease predictions. |
    | `topk_comb_zscores` | `numpy.ndarray`, shape `(100,)` | Combined Z-scores for the top 100 disease predictions. |


## Build and run servers:
Use `docker-compose` commands (or `docker compose` if `docker-compose` command doesn't exist)
   - Setup or use current`docker-compose.yml` and `Dockerfile`
   - Create or modify `.env` file
   - Build container: `docker-compose build` 
   - Start container: `docker-compose up -d` (`-d` to run the container in the background)


## Post-setup in server bash:
1. Make migrations after running the containers
    - Log in to the server bash shell:
      - `docker-compose exec web bash` (`web` is the web container ID as defined in  `docker-compose.yml`)
    - Make migrations:
      - `python manage.py makemigrations`
      - `python manage.py migrate`
2. Update database (inside the server bash)
    - `sh load_data.sh` (modify data file paths if necessary)

## To apply changes in production:
To apply changes for updates in HTML templates or Django code in production:  
- To apply HTML template changes: restart only the Django web service:
  `docker-compose restart web`  
  (necessary due to Django's template chaching with `DEBUG=False` in production)
- To apply changes in python codes: both rebuild and restart are needed: 
  `docker-compose up -d --build web`

*Note: `web` is the Django web service name as specified in `docker-compose.yml`. Check this with `docker-compose config --services`*


## Access the webserver:
1. Locally (development):
    - [server ip]:[host port] (`localhost:8402` as defined in `docker-compose.yml`)
2. Publicly (production):
    - Make sure the webserver is running smoothly on your server
    - Contact the server owner/technician (BioHPC) to request a subdomain
  
## Contact
Please contact yl986@cornell.edu if you have any questions..
