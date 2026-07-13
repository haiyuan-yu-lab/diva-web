# import os
from django.core.management.base import BaseCommand
from django.db.models import Q
from mainapp.models import Protein, Variant, Disease
from pathlib import Path
from typing import Dict
import logging
import math
import pandas as pd
import json, pickle
from tqdm import tqdm

log = logging.getLogger("main")


"""
Load variant data
"""

def load_disease_vocab(dis_info_fpath: Path, mondo_ref_fpath: Path):
    """
    Load disease data
    """
    insert_buffer = []

    df_dis_info = pd.read_csv(dis_info_fpath).drop_duplicates(['disease_name', 'mondo_id'])
    # with open(embed_fpath, 'rb') as f:
    #     dis_emb_dict = pickle.load(f)
    #     emb_vocab2idx = dict(zip(dis_emb_dict['disease'], range(len(dis_emb_dict['disease']))))
        # emb_vecs = dis_emb_dict['emb']

    with open(mondo_ref_fpath) as f:
        mondo_info_dict = json.load(f)

    for i, record in df_dis_info.iterrows():
        record_name = record['disease_name']
        mondo_id = record['mondo_id']
        if not isinstance(mondo_id, str):
            mondo_id = ''
        if mondo_id in mondo_info_dict:
            name_display = mondo_info_dict[mondo_id]['name']
        else:
            name_display = record_name
        if name_display in ['', 'not provided', 'not specified']:
            name_display = ''
        # vec_idx = emb_vocab2idx.get(record_name, None)
        dis_emb_idx = int(record['dis_emb_idx']) if not math.isnan(record['dis_emb_idx']) else None

        disease = Disease(name=record_name,
                    name_display=name_display,
                    mondo_id=mondo_id.replace(':', '_'),
                    description=record['definition'],
                    cui=record['CUI'],
                    emb_index=dis_emb_idx
                    )
        # if record_name in emb_terms:
        #     idx = emb_terms.index(record_name)
        #     embedding = emb_vecs[idx]
        #     disease.set_embedding(embedding)
        insert_buffer.append(disease)

    print(f"Inserting {i+1} diseases...")
    Disease.objects.bulk_create(insert_buffer, batch_size=500, ignore_conflicts=True)
    print('Done')


def load_variants(variant_fpath: Path, pred_result_pickle: Path = None, dis_score_kde_fpath: Path = None, dis_col='disease_name'):
    """
    Load protein meta data (tab-delimited file) containing the following fields:
        UniProt, ID, name, length, gene, function
    """
    insert_buffer = []
    df_vars = pd.read_csv(variant_fpath)
    dis_res_dict = dict()
    if pred_result_pickle:
        with open(pred_result_pickle, 'rb') as f:
            dis_res_dict = pickle.load(f)
    
    if dis_score_kde_fpath:
        with open(dis_score_kde_fpath, 'rb') as f:
            var2score_kde = pickle.load(f)

    for i, record in tqdm(df_vars.iterrows(), total=len(df_vars)):
        if record['source'] == 'gnomad':
            continue
        chrom = record['CHR'] if not isinstance(record['CHR'], float) else None
        coord = record['POS'] if pd.notna(record['CHR']) else None
        var_id = '{}_{}{}{}'.format(record['UniProt'], record['REF_AA'], record['Protein_position'], record['ALT_AA'])
        var_disease = Disease.objects.filter(name=record[dis_col]).first()
        
        mondo_id = var_disease.mondo_id if var_disease else ''
        var_key = record['prot_var_id']
        var_dis_pred = dis_res_dict.get(var_key, None)
        pred_bin_score = record['patho_prob'] if 'patho_prob' in record else None
        afmis_score = record['afmis'] if 'afmis' in record else None
        clinsig = record['Pathogenicity'] if 'Pathogenicity' in record else 'VUS'
        target_dis_score = record['pos_score'] if not math.isnan(record['pos_score']) else None
        target_dis_zscore = record['pos_dis_zscore'] if not math.isnan(record['pos_dis_zscore']) else None
        comb_zscore = record['diva_comb_zscore'] if not math.isnan(record['diva_comb_zscore']) else None
        target_dis_idx = record['pheno_idx']  # 0 if not in vocabulary ('[UNK]')
        gene_name = record['GeneSymbol'].split(';')[0] if record['GeneSymbol'] else ''
        ref_n = record['REF_N'] if pd.notna(record['REF_N']) else None
        alt_n = record['ALT_N'] if pd.notna(record['ALT_N']) else None
        protein, created = Protein.objects.get_or_create(
            uniprot_acc=record['UniProt'],
            defaults={
                "entry_id": '{}_HUMAN'.format(record['UniProt'].split('-')[0]),
                "entry_name": '',
                "gene_name": gene_name,
                "length": record['prot_length']
            }
        )

        variant = Variant(uniprot_acc=protein,
                          source=record['source'],
                          var_id=var_id,
                          chrom=chrom,
                          coord_hg38=coord,
                          ref_n=ref_n,
                          alt_n=alt_n,
                          resnum=record['Protein_position'],
                          ref_aa=record['REF_AA'],
                          alt_aa=record['ALT_AA'],
                          clnsig=clinsig,
                          pred_bin_score=pred_bin_score,
                          afmis_score=afmis_score,
                          pred_dis_label_score=target_dis_score,
                          pred_dis_label_z_score=target_dis_zscore,
                          pred_comb_score=comb_zscore,
                          mondo_id=mondo_id,
                          disease=var_disease,
                          disease_label_idx=target_dis_idx)
        dis_score_kde = var2score_kde.get(var_key, None)
        variant.set_disease_prediction(var_dis_pred, dis_score_kde)

        insert_buffer.append(variant)

    print(f"Inserting {i+1} variants...")
    variants = Variant.objects.bulk_create(insert_buffer, batch_size=500, ignore_conflicts=True)
    print("Done")
    return
    

class Command(BaseCommand):
    help = 'Import variant data'

    def add_arguments(self, parser):
        parser.add_argument("--disease_info_file",
                            help="Path to a disease vocabulary")
        # parser.add_argument("--disease_emb",
        #                     help="Path to a disease embedding file")
        parser.add_argument("--mondo_cache",
                            help="Path to a cached MONDO information")
        parser.add_argument("--skip_disease", action='store_true',
                            help="If present, skip disease data loading")
        parser.add_argument("--known_variants",
                            help="Path to a known variant file")
        parser.add_argument("--var_pred_pickle",
                            help="Path to known variants prediction result file")
        parser.add_argument("--var_kde_cache",
                            help="Path to known variants pre-calculated disease score density")
        
        parser.add_argument("--vus_file",
                            help="Path to a VUS information file")
        parser.add_argument("--vus_pred_pickle",
                            help="Path to VUS prediction result file")
        parser.add_argument("--vus_kde_cache",
                            help="Path to VUS pre-calculated disease score density")
        
        
    def handle(self, *args, **options):
        if not options['skip_disease']:
            
            Disease.objects.all().delete() # this will delete all other tables, as there are foreign keys
            dis_info_fpath = Path(options['disease_info_file'])
            # dis_emb_fpath = Path(options['disease_emb'])
            mondo_info_fpath = Path(options['mondo_cache'])
            assert dis_info_fpath.is_file(), "Disease vocabulary file doesn't exist"
            # assert dis_emb_fpath.is_file(), "Disease embedding file doesn't exist"
            assert mondo_info_fpath.is_file(), "MONDO cache data doesn't exist"

            self.stdout.write(self.style.NOTICE('Start loading disease data...'))
            load_disease_vocab(dis_info_fpath, mondo_info_fpath)
            self.stdout.write(self.style.SUCCESS('Disease data loading complete.'))
        else:
            self.stdout.write(self.style.NOTICE('Skip disease data loading...'))

        Variant.objects.all().delete() # this will delete all other tables, as there are foreign keys
        known_vars_fpath = Path(options['known_variants'])
        var_pred_pickle = Path(options['var_pred_pickle'])
        var_kde_file = Path(options['var_kde_cache'])

        vus_fpath = Path(options['vus_file'])
        vus_pred_pickle = Path(options['vus_pred_pickle'])
        vus_kde_file = Path(options['vus_kde_cache'])

        assert known_vars_fpath.is_file(), "Known variant data doesn't exist"
        assert var_pred_pickle.is_file(), "Known variant prediction result file doesn't exist"
        assert var_kde_file.is_file(), "Known variant KDE cache file doesn't exist"
        
        assert vus_fpath.is_file(), "VUS variant data doesn't exist"
        assert vus_pred_pickle.is_file(), "VUS prediction result file doesn't exist"
        assert vus_kde_file.is_file(), "VUS KDE cache file doesn't exist"
        
        self.stdout.write(self.style.NOTICE('Start loading variant data...'))
        known_variants = load_variants(known_vars_fpath, var_pred_pickle, var_kde_file)
        vus_variants = load_variants(vus_fpath, vus_pred_pickle, vus_kde_file)
        self.stdout.write(self.style.SUCCESS('Variant data loading complete.'))

