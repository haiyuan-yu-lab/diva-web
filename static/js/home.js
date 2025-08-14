// Switching between different types of variant identifiers
$('#id-select').change(function(){
    if ($(this).val() == 'prot'){
        $('#prot-group').show();
        $('#chrom-group').hide();
    } else {
        $('#prot-group').hide();
        $('#chrom-group').show();
    }
});
$('#id-select').trigger('change');

// Switching between UniProt accession and gene name
$('#search-type').change(function () {
    if ($(this).val() == 'uniprot') {
        $('#uniprot-group').show();
        $('#gene-group').hide();
    } else {
        $('#uniprot-group').hide();
        $('#gene-group').show();
    }
});
$('#search-type').trigger('change');

// Switching between UniProt accession and gene name
// $('#prot-gene').change(function(){
//     if ($(this).val() == 'uniprot'){
//         $('#uniprot-group').show();
//         $('#gene-group').hide();
//     } else {
//         $('#uniprot-group').hide();
//         $('#gene-group').show();
//     }
// });
// $('#prot-gene').trigger('change');

// Switching between disease name and MedGen
// $('#dis-med').change(function(){
//     if ($(this).val() == 'diseasename'){
//         $('#disease-group').show();
//         $('#medgen-group').hide();
//     } else {
//         $('#disease-group').hide();
//         $('#medgen-group').show();
//     }
// });
// $('#dis-med').trigger('change');
