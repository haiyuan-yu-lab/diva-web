from django.shortcuts import render, loader, get_object_or_404, get_list_or_404
from django.http import Http404, HttpResponse, HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.db.models import Q
from django.conf import settings
from mainapp.models import Protein, Variant, Disease
import os
import io
import base64
import pandas as pd
from tempfile import NamedTemporaryFile
# import plotly.express as px
from scipy import stats
import seaborn as sns
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

import matplotlib.pyplot as plt
# Create your views here.


def index(request):
    # orgs = (Protein.objects.order_by().values_list("organism", flat=True).distinct())
    all_proteins = Protein.objects.all()
    
    context = {'all_proteins': all_proteins.order_by('uniprot_acc'),
               'all_genes': all_proteins.exclude(gene_name='').values('gene_name').order_by('gene_name').distinct()}
    context['active_tab'] = "index"
    # context["organisms"] = Organism.objects.filter(pk__in=orgs)
    return render(request, "index.html", context)
    # return HttpResponse(loader.get_template("index.html").render(context=context, request=request))


def about(request):
    return render(request, "about.html", {'active_tab': 'about'})


def downloads(request):
    return render(request, "downloads.html", {'active_tab': 'downloads'})


def varsearch(request):
    """
    Variant search
    """
    # TODO:
    return render(request, "varsearch.html")

    
def protsearch(request):
    if request.POST['search-type'] == 'uniprot':
        uniprot_id = request.POST.get('uniprot', '').strip().upper()
        # if request.POST['prot-gene'] == 'uniprot':
        return HttpResponseRedirect(reverse('protein_detail', args=(uniprot_id,)))
    else:
        request_gene = request.POST.get('gene-name', '').strip().upper()
        protein = Protein.objects.filter(gene_name__iexact=request_gene).first()
        if protein is None:
            raise Http404("%s is not found in our database." % request_gene)
        return HttpResponseRedirect(reverse('protein_detail', args=(protein.uniprot_acc,)))
    

def protein_detail(request, uniprot_acc):
    protein = get_object_or_404(Protein, uniprot_acc=uniprot_acc.upper())
    # structureList = get_list_or_404(StructuralModel.objects.order_by('priority'), uniprot_acc=uniprot_acc)
    # domainList = list(PfamDomain.objects.filter(uniprot_acc=uniprot_acc).order_by('start'))
    variant_list = list(Variant.objects.filter(uniprot_acc__uniprot_acc=uniprot_acc).order_by('resnum', 'alt_aa'))
    disease_list = sorted(set([variant.disease_name() for variant in variant_list if variant.has_disease_label()]))
    variant_positions = [mut.resnum for mut in variant_list]
    patho_var_positions = [mut.resnum for mut in variant_list if mut.clnsig.lower() == 'pathogenic']
    
    context = {'protein': protein,
               'all_variants': variant_list,
               'num_variants': len(variant_list),
               'variant_positions': variant_positions,
               'pathogenic_positions': patho_var_positions,
               'diseases': disease_list}
    context['active_tab'] = "protein_detail"
    return HttpResponse(render(request, 'protein_detail.html', context))


def variant_detail(request, uniprot_acc, aa_change):
    """
    Return variant prediction and KDE plot as base64 string (no file saved).
    """
    variant_id = '_'.join([uniprot_acc, aa_change])
    topk = 10
    variant = Variant.objects.filter(var_id__exact=variant_id).first()
    if variant is None:
        return JsonResponse({
            'message': f'Error: {variant_id} not found',
            'has_pred': False
        })
    dis_score_kde_xy = variant.get_dis_score_distribution()
    disease_label_idx = variant.disease_label_idx
    target_dis_score = variant.pred_dis_label_score
    pred_topk_dis_idx = variant.get_topk_indices()
    pred_topk_dis_scores = variant.get_topk_scores()
    topk_dis_list = []
    topk_dis_scores = []
    if dis_score_kde_xy is None or target_dis_score is None:
        return JsonResponse({
            'variant': {
                'id': variant.var_id,
                'disease': variant.disease_name(),
                'aa_change': aa_change,
            },
            'message': f'No prediction for: {variant_id}',
            'has_pred': False
        })
    dis_score_kde_xy = dis_score_kde_xy.astype(float)
    plt.figure(figsize=(8, 5))
    ax = sns.lineplot(x=dis_score_kde_xy[0], y=dis_score_kde_xy[1])
    plt.fill_between(dis_score_kde_xy[0], dis_score_kde_xy[1], color='tab:blue', alpha=0.1)
    highlight_y = 0.5
    ax.annotate('submitted\ndisease', xy=(target_dis_score, highlight_y), xytext=(target_dis_score, highlight_y+2),
                arrowprops=dict(arrowstyle='->', relpos=(0.5, 0), color='red'), ha='center', fontsize=12)
    ax.set_title('Distribution of predicted disease specificity score', fontsize=14)
    ax.set_xlabel('Predicted disease specificity score', fontsize=14)
    ax.set_ylabel('Density', fontsize=14)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=200)
    plt.close()
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    if pred_topk_dis_idx is not None:
        for rec_idx, dis_score in zip(pred_topk_dis_idx[:topk], pred_topk_dis_scores[:topk]):
            rec_dis = Disease.objects.filter(emb_index=rec_idx).first()
            topk_dis_list.append((rec_dis.name, round(float(dis_score), 4)))

    target_disease = variant.disease.name_display
    return JsonResponse({
        'variant': {
            'id': variant.var_id,
            'disease': variant.disease_name(),
            'aa_change': aa_change,
        },
        'diseases': topk_dis_list,
        'submitted_disease': target_disease,
        'target_dis_score': round(float(target_dis_score), 4),
        'has_pred': True,
        'message': f'Get prediction data for {variant_id}',
        'plot_base64': img_base64
    })


# def variant_detail(request, uniprot_acc, aa_change):
#     # ref_aa, pos, alt_aa = aa_change[0], aa_change[1:-1], aa_change[-1]
#     variant_id = '_'.join([uniprot_acc, aa_change])
#     topk = 10  # show top-10 predictions
#     variant = Variant.objects.filter(var_id__exact=variant_id).first()
#     if variant is None:
#         return JsonResponse({
#             'message': f'Error: {variant_id} not found',
#             'has_pred': False
#         })
#     # disease_scores = variant.get_dis_scores()
#     dis_score_kde_xy = variant.get_dis_score_distribution()
#     disease_label_idx = variant.disease_label_idx
#     target_dis_score = variant.pred_dis_label_score
#     pred_topk_dis_idx = variant.get_topk_indices()
#     pred_topk_dis_scores = variant.get_topk_scores()
#     topk_dis_list = []
#     topk_dis_scores = []
    
#     if dis_score_kde_xy is None or target_dis_score is None:
#         return JsonResponse({
#             'variant': {
#                 'id': variant.var_id,
#                 'disease': variant.disease_name(),
#                 'aa_change': aa_change,
#             },
#             'message': f'No prediction for: {variant_id}',
#             'has_pred': False
#         })

#     os.makedirs(os.path.join(settings.MEDIA_ROOT, 'variant_plots'), exist_ok=True)
#     dis_score_kde_xy = dis_score_kde_xy.astype(float)
#     # Generate KDE plot
#     plt.figure(figsize=(8, 5))
#     # ax = sns.kdeplot(disease_scores, fill=True)
#     ax = sns.lineplot(x=dis_score_kde_xy[0], y=dis_score_kde_xy[1])
#     plt.fill_between(dis_score_kde_xy[0], dis_score_kde_xy[1], color='tab:blue', alpha=0.1)
#     highlight_y = 0.5
#     # target_dis_score = disease_scores[disease_label_idx]
#     ax.annotate('submitted\ndisease', xy=(target_dis_score, highlight_y), xytext=(target_dis_score, highlight_y+2), 
#                 arrowprops=dict(arrowstyle='->', relpos=(0.5, 0), color='red'), ha='center', fontsize=12,
#                 )
#     ax.set_title('Distribution of predicted disease specificity score', fontsize=14)
#     ax.set_xlabel('Predicted disease specificity score', fontsize=14)
#     ax.set_ylabel('Density', fontsize=14)
#     plt.tight_layout()
#     # Save to temporary file
#     with NamedTemporaryFile(suffix='.png', delete=True) as tmp:
#         plt.savefig(tmp.name, format='png', dpi=200)
#         plt.close()
#         # Read file back into memory
#         tmp.seek(0)
#         img_data = tmp.read()
        
#         # Create a persistent file in MEDIA_ROOT if needed
#         filename = f'variant_{variant_id}.png'
#         filepath = os.path.join(settings.MEDIA_ROOT, 'variant_plots', filename)
#         os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
#         with open(filepath, 'wb') as f:
#             f.write(img_data)
    
#     # Return URL to the saved file
#     plot_url = os.path.join(settings.MEDIA_URL, 'variant_plots', filename)
#     if pred_topk_dis_idx is not None:
#         for rec_idx, dis_score in zip(pred_topk_dis_idx[:topk], pred_topk_dis_scores[:topk]):
#             rec_dis = Disease.objects.filter(emb_index=rec_idx).first()
#             # cur_score_percentile = stats.percentileofscore(disease_scores, disease_scores[rec_idx])
#             topk_dis_list.append((rec_dis.name, round(float(dis_score), 4)))
#             # topk_dis_scores.append(round(disease_scores[rec_idx], 3))
    
#     return JsonResponse({
#         'variant': {
#             'id': variant.var_id,
#             'disease': variant.disease_name(),
#             'aa_change': aa_change,
#         },
#         'diseases': topk_dis_list,
#         # 'diseases': {'name': topk_dis_list,
#         #              'score': topk_dis_scores},
#         'has_pred': True,
#         'message': f'Get prediction data for {variant_id}',
#         'plot_url': plot_url
#     })

