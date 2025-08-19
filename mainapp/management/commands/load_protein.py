# import os
from django.core.management.base import BaseCommand
from django.db.models import Q
from mainapp.models import Protein
from pathlib import Path
from typing import Dict, List
import json
import pandas as pd


"""
Load protein meta data
"""

def load_protein(fpath: Path, selected_prots = None) -> Dict:
    """
    Load protein meta data (tab-delimited file) containing the following fields:
        UniProt, ID, name, length, gene, function
    """
    insert_buffer = []
    if fpath.suffix in ['.txt', '.tsv']:
        sep = '\t'
    else:
        sep = ','
    df_protein = pd.read_csv(fpath, sep=sep)
    if selected_prots:
        df_protein = df_protein[df_protein['UniProt'].isin(selected_prots)].reset_index(drop=True)
    # if seq_fpath is None:
    #     uprot2seq = {}
    # else:
    #     with open(seq_fpath) as f:
    #         uprot2seq = json.load(f)

    for i, record in df_protein.iterrows():
        insert_buffer.append(
                Protein(uniprot_acc=record['UniProt'],
                        entry_id=record['ID'],
                        entry_name=record['name'],
                        gene_name=record['gene'],
                        length=record['length'],
                        description=record['function'])
            )

    print(f"Inserting {i+1} canonical proteins...")
    proteins = Protein.objects.bulk_create(insert_buffer,
                                           batch_size=500,
                                           ignore_conflicts=True)
    print("Done")
    print("Creating uniprot_accession -> protein dictionary...")
    return {p.uniprot_acc: p for p in proteins}


def create_protein_isoform_objects(isoform_dict: Dict):
    insert_buffer = []
    for i, (uniprot, prot_length) in enumerate(isoform_dict.items()):
        uprot_canonical = uniprot.split('-')[0]
        canonical = Protein.objects.filter(uniprot_acc=uprot_canonical).first()
        if canonical:
            insert_buffer.append(
                Protein(uniprot_acc=uniprot,
                        entry_id=canonical.entry_id,
                        entry_name=canonical.entry_name,
                        gene_name=canonical.gene_name,
                        description=canonical.description,
                        length=prot_length)
            ) 
    
    print(f"Inserting {i+1} protein isoforms...")
    proteins = Protein.objects.bulk_create(insert_buffer,
                                           batch_size=500,
                                           ignore_conflicts=True)
    print("Done")
    print("Creating isoform uniprot_accession -> protein dictionary...")
    return {p.uniprot_acc: p for p in proteins}


class Command(BaseCommand):
    help = 'Import protein meta data into the Protein model'
    def add_arguments(self, parser):
        parser.add_argument("--protein_data_dir",
                            help="Path to protein information directory containing files "
                                 "including at least the following columns: "
                                 "`UniProt` `name` `gene` `function` `length`")
        parser.add_argument("--variant_files", nargs='+', help="List of variant files")
        # parser.add_argument("--sequence_data",
        #                     help="Path to a protein sequence file")
    
    
    def handle(self, *args, **options):
        Protein.objects.all().delete() # this will delete all other tables, as there are foreign keys
        data_root = Path(options['protein_data_dir'])
        assert data_root.exists(), "Protein meta data doesn't exist"
        selected_prots = set()
        prot_isoforms = dict()
        for var_file in options['variant_files']:
            try:
                df_var = pd.read_csv(var_file)[['UniProt', 'prot_length']].drop_duplicates().reset_index(drop=True)
                prot_canonical = df_var['UniProt'].apply(lambda x: x.split('-')[0]).drop_duplicates().tolist()
                df_iso = df_var[df_var['UniProt'].str.contains('-')]
                prot_isoforms.update(dict(zip(df_iso['UniProt'], df_iso['prot_length'])))
                selected_prots.update(prot_canonical)
            except FileNotFoundError:
                pass
        
        for data_fpath in data_root.glob('*txt'):
            proteins = load_protein(data_fpath, selected_prots)
        
        create_protein_isoform_objects(prot_isoforms)

        self.stdout.write(self.style.SUCCESS('Protein data imported successfully.'))