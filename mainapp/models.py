from django.db import models
import numpy as np
import pickle

# Create your models here.


class Protein(models.Model):
    # we support UniProt and Gene Symbols, max_lengths are 25, which may be
    # too long for the present, but maybe not enough in the future!
    uniprot_acc = models.CharField(max_length=25, unique=True)
    entry_id = models.CharField(max_length=30, default="")
    entry_name = models.CharField(max_length=150, default="")
    gene_name = models.CharField(max_length=55, default="")
    description = models.TextField(default="")
    length = models.IntegerField(default=0)
    # sequence = models.TextField(default='')


def unzip_res_range(res_range):
    result_list = []
    for chars in res_range[1:-1].split(','):
        if '-' in chars:
            result_list += list(range(int(chars.split('-')[0]), int(chars.split('-')[1]) + 1))
        else:
            result_list += [int(chars)]
    return result_list


class Disease(models.Model):
    id = models.AutoField(primary_key=True)
    mondo_id = models.CharField(max_length=15, default='')
    name = models.TextField()
    name_display = models.TextField(default='')
    description = models.TextField(default='')
    # embedding = models.JSONField(null=True)
    cui = models.CharField(max_length=8, default='')
    emb_index = models.IntegerField(null=True)

    # def set_embedding(self, emb_arr: np.ndarray):
    #     self.embedding = emb_arr.tolist()

    # def get_embedding(self):
    #     if self.embedding is None:
    #         return None
    #     return np.array(self.embedding)


class Variant(models.Model):
    id = models.AutoField(primary_key=True)
    uniprot_acc = models.ForeignKey(Protein, on_delete=models.CASCADE)
    source = models.CharField(max_length=7)
    var_id = models.CharField(max_length=20)
    chrom = models.CharField(max_length=2, null=True)
    coord_hg38 = models.IntegerField(null=True, blank=True)
    # coord_hg19 = models.IntegerField(null=True, blank=True)
    ref_n = models.CharField(max_length=1, null=True)
    alt_n = models.CharField(max_length=1, null=True)
    resnum = models.IntegerField()
    ref_aa = models.CharField(max_length=1)
    alt_aa = models.CharField(max_length=1)
    clnsig = models.CharField(max_length=22)
    mondo_id = models.CharField(max_length=15, default='')
    # disease = models.TextField(default='')
    disease = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True, blank=True)
    disease_label_idx = models.IntegerField(null=True)
    pred_bin_score = models.FloatField(null=True, blank=True)
    afmis_score = models.FloatField(null=True, blank=True)
    pred_topk_indices = models.BinaryField(null=True)
    pred_topk_scores = models.BinaryField(null=True)
    pred_topk_zscores = models.BinaryField(null=True)
    pred_topk_comb_zscores = models.BinaryField(null=True)
    pred_dis_label_score = models.FloatField(null=True, blank=True)
    pred_dis_label_z_score = models.FloatField(null=True, blank=True)
    pred_comb_score = models.FloatField(null=True, blank=True)
    # pred_dis_scores = models.BinaryField(null=True)
    score_kde = models.BinaryField(null=True)

    def aa_change(self):
        return self.ref_aa + str(self.resnum) + self.alt_aa
    
    def disease_name(self):
        if self.clnsig.lower() == 'benign':
            return ''
        if not self.disease:
            return ''
        return self.disease.name_display
    
    def has_disease_label(self):
        return self.disease_name() != ''
    
    def set_disease_prediction(self, pred_dict, score_kde):
        if pred_dict is None:
            self.pred_topk_indices = None
            self.pred_topk_scores = None
            self.pred_topk_zscores = None
            self.pred_topk_comb_zscores = None
            # self.pred_dis_scores = None
            self.score_kde = None
            self.disease_label_idx = None
        else:
            self.pred_topk_indices = pickle.dumps(pred_dict['topk_indices'])
            self.pred_topk_scores = pickle.dumps(pred_dict['topk_scores'])
            self.pred_topk_zscores = pickle.dumps(pred_dict['topk_zscores'])
            self.pred_topk_comb_zscores = pickle.dumps(pred_dict['topk_comb_zscores'])
            # self.pred_dis_scores = pickle.dumps(pred_dict['dis_score'])
            self.disease_label_idx = pred_dict['label']
            if score_kde is not None:
                self.score_kde = pickle.dumps(score_kde)
            else:
                self.score_kde = None

    # def get_dis_scores(self):
    #     if self.pred_dis_scores is not None:
    #         return pickle.loads(self.pred_dis_scores)
    #     return None
    def get_dis_score_distribution(self):
        # Load pre-computed KDE values for disease scores
        if self.score_kde is not None:
            return pickle.loads(self.score_kde)
        return None
    
    def get_topk_indices(self):
        if self.pred_topk_indices is not None:
            return pickle.loads(self.pred_topk_indices)
        return None
    
    def get_topk_scores(self):
        if self.pred_topk_scores is not None:
            return pickle.loads(self.pred_topk_scores)
        return None

    def get_topk_zscores(self):
        if self.pred_topk_zscores is not None:
            return pickle.loads(self.pred_topk_zscores)
        return None

    def get_topk_comb_zscores(self):
        if self.pred_topk_comb_zscores is not None:
            return pickle.loads(self.pred_topk_comb_zscores)
        return None


class StructuralModel(models.Model):
    modelname = models.CharField(max_length=32, primary_key=True)  # Length 6 for PDB models and 32 for homology models.
    uniprot_acc = models.ForeignKey(Protein, on_delete=models.CASCADE)
    source = models.CharField(max_length=3)
    pdb = models.CharField(max_length=4)  # For homology models this is the template PDB.
    chain = models.CharField(max_length=4)  # For homology models this is the template chain.
    coverage = models.FloatField()
    uniprot_res = models.TextField()
    model_res = models.TextField()
    filename = models.CharField(max_length=39)
    priority = models.IntegerField(default=1)

    def uniprot_res_list(self):
        return unzip_res_range(self.uniprot_res)


class PfamDomain(models.Model):
    id = models.AutoField(primary_key=True)
    uniprot_acc = models.ForeignKey(Protein, on_delete=models.CASCADE)
    pfam_acc = models.CharField(max_length=7)
    start = models.IntegerField()
    stop = models.IntegerField()


class PathPred(models.Model):
    id = models.AutoField(primary_key=True)
    source_id = models.CharField(max_length=12)
    polyphen = models.FloatField(null=True)
    sift = models.FloatField(null=True)
    provean = models.FloatField(null=True)
    cadd = models.FloatField(null=True)
    mcap = models.FloatField(null=True)
    metalr = models.FloatField(null=True)
    metasvm = models.FloatField(null=True)
    revel = models.FloatField(null=True)
    vest4 = models.FloatField(null=True)
    pivotal = models.FloatField()
    confidence = models.CharField(max_length=9)