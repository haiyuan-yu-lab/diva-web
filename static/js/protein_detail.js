// GLOBAL variable to track currently selected variant
let currentSelectedVariant = undefined;
let currentPredPlotContainer = undefined;
var mutHighlighted = undefined;
var mutOriginalColor = undefined;
var currMutResidue = undefined;
var currMutResColor = undefined;

// Function that draws a variants on protein.
function drawVariants(protColor, variantColor, protLength, variantPositions) {
    // Clear previous SVG if exists
    // d3.select("#" + id).select("svg").remove();

    // Setup SVG dimensions
    // const containerWidth = document.getElementById(id).clientWidth;
    // const svg = d3.select("#" + id)
    //     .append("svg")
    //     .attr("width", containerWidth)
    //     .attr("height", 50);

    // Calculate residue width
    // var residueWidth = containerWidth / protLength;
    console.log('Draw all variants')
    console.log('Container width', containerWidth)
    mainSvgContainer.append("rect")
        .attr("class", "protein-backbone")
        .attr("x", 0)
        .attr("y", 0)
        .attr("width", containerWidth)
        // .attr("height", 20)
        .attr("height", 20)
        .attr("fill", protColor)
        .attr("rx", 3)
        .attr("ry", 3);
    // Draw protein backbone
    // svg.append("rect")
    //     .attr("x", 0)
    //     .attr("y", 10)
    //     .attr("width", containerWidth)
    //     .attr("height", 20)
    //     .attr("fill", protColor);

    // Draw variants
    variantPositions.forEach(pos => {
        if (pos >= 1 && pos <= protLength) {
            // console.log(pos)
            drawSingleResidue(pos, variantColor)
            // mainSvgContainer.append("rect")
            //     .attr("x", (pos - 1) * residueWidth)
            //     .attr("y", 10)
            //     .attr("width", residueWidth)
            //     .attr("height", 20)
            //     .attr("fill", variantColor)
            //     .attr("pos", pos)  // Store position as attribute
            //     .append("title")  // Tooltip
            //     .text(`Variant at position ${pos}`);
            
        }
    });
}

function showSelectedDisease(id, selectElement) {
    // Get the selected disease from the passed select element
    const selectedDisease = selectElement.value;
    
    mainSvgContainer.selectAll(".variant-highlight").remove();
    if (currentSelectedVariant) {
        document.getElementById(currentSelectedVariant).classList.remove('table-primary');
    }
    // Calculate residue width
    var residueWidth = containerWidth / protLength;
    
    console.log("Selected:", selectedDisease);
    // If a disease is selected (not "All" or "empty"), highlight those variants
    if (selectedDisease && selectedDisease !== "empty" && selectedDisease !== "All") {
        // Get variants associated with the selected disease
        const diseaseVariants = diseaseData[selectedDisease]['residues'] || [];
        const diseaseColor = diseaseData[selectedDisease]['color'];
        // console.log("All disease data:", diseaseVariants);
        
        // Highlight disease-specific variants
        // diseaseVariants.forEach(pos => {
        //     if (pos >= 1 && pos <= protLength) {
        //         mainSvgContainer.append("rect")
        //             .attr("class", "variant-highlight")
        //             .attr("x", (pos - 1) * residueWidth)
        //             .attr("y", 0)
        //             .attr("width", 1.5 * residueWidth)
        //             .attr("height", 20)
        //             .attr("fill", diseaseColor)
        //             .attr("pos", pos)  // Store position as attribute
        //             .append("title")  // Enhanced tooltip
        //             .text(`${selectedDisease} variant at position ${pos}`);
        //     }
        // });
        const diseaseCheckbox = document.getElementById('disvarCheckbox');
        if (diseaseCheckbox) diseaseCheckbox.checked = false;
        // Apply to variant table
        
        // const vusCheckbox = document.getElementById('vusCheckbox');
        // if (vusCheckbox.checked) {
        //     filterVUSAndDiseaseVars(selectedDisease);
        // } else {
        //     filterSelectedDiseaseVars(selectedDisease);
        // }
    }
    toggleVariantFilter();
}

// Data initialization function - call this when your page loads
function initializeProteinViewer(proteinLength, allVariantPositions) {
    // Store data in window for access by the showSelectedDisease function
    // window.proteinLength = proteinLength;
    // window.allVariantPositions = allVariantPositions;
    // window.diseaseVariantMap = diseaseVariantMap;
    
    // Store the main container reference
    // let svgWidth = $("#variant-plot").width();
    // mainSvgContainer = d3.select("#variant-plot").append("svg")
    //     .attr("width", "100%")
    //     .attr("height", 60);
    
    // Draw initial protein backbone
    // Initial drawing with all variants
    // You can call your original drawVariants function here
    console.log('Initialize protein viewer')
    drawVariants(
        // "variant-plot",                // Container ID
        proteinColor,        // Protein color
        variantColor,        // Variant color
        proteinLength,            // Protein length
        allVariantPositions  // Variant positions
    );
}

// Draw a rectangle for a single residue
function drawSingleResidue(resNum, fillColor="#fb6a4a") {
    // console.log('Draw residue' + String(resNum))
    // var rectStart = 0.1 * svgWidth + (resNum - 1) * 0.8 * svgWidth / protLength;
    var residueWidth = containerWidth / protLength
    // console.log(resNum)
    // console.log(residueWidth)
    // console.log("x", (resNum - 1) * residueWidth)
    // var residueWidth = Math.max(0.8 * svgWidth / protLength, 1);
    mainSvgContainer.append("rect")
        .attr("class", "res res-" + String(resNum))
        .attr("x", (resNum - 1) * residueWidth)
        .attr("y", 0)
        .attr("width", residueWidth)
        .attr("height", 20)
        .attr("fill", fillColor);
}

// Remove the rectangle of a single residue
function removeSingleResidue(resNum) {
    mainSvgContainer.selectAll("rect.res-" + String(resNum)).remove();
}

// Remove all residue rectangles
function removeAllResidue() {
    mainSvgContainer.selectAll("rect.res").remove();
}


function resetByButton() {
    // 1. Reset table row highlights
    if (currentSelectedVariant) {
        document.getElementById(currentSelectedVariant)?.classList.remove('table-primary');
        currentSelectedVariant = undefined;
    }

    // Clear protein visualization highlights
    d3.selectAll(".variant-highlight").remove();

    // Reset disease dropdown to default
    const diseaseSelect = document.getElementById('disease-select');
    if (diseaseSelect) {
        diseaseSelect.value = "empty";
    }

    // Remove prediction results
    const predPlotContainer = document.getElementById('plot-container');
    if (predPlotContainer) {
        predPlotContainer.style.display = 'none';
    }
    const predTableContainer = document.getElementById('disease-table-container');
    if (predTableContainer) {
        predTableContainer.style.display = 'none';
    }

    // Reset the mutation table
    resetMutTable();

    // Reset checkboxes
    const vusCheckbox = document.getElementById('vusCheckbox');
    const diseaseCheckbox = document.getElementById('disvarCheckbox');
    if (vusCheckbox) vusCheckbox.checked = false;
    if (diseaseCheckbox) diseaseCheckbox.checked = false;
}


function toggleVariantFilter() {
    const vusCheckbox = document.getElementById('vusCheckbox');
    const diseaseCheckbox = document.getElementById('disvarCheckbox');
    const diseaseElement = document.getElementById('disease-select');
    const selectedDisease = diseaseElement.value;
    const is_disease_specified = selectedDisease && selectedDisease !== "empty" && selectedDisease !== "All";

    // console.log(is_disease_specified);
    // console.log(selectedDisease);
    // const clinsig = vusCheckbox.checked ? "VUS" : "";
    if (vusCheckbox.checked && diseaseCheckbox.checked) {
        filterVUSAndDiseaseVars("");
        // Reset disease dropdown to default
        if (diseaseElement) {
            diseaseElement.value = "empty";
        }
    } else if (vusCheckbox.checked && is_disease_specified) {
        filterVUSAndDiseaseVars(selectedDisease);
    } else if (vusCheckbox.checked) {
        filterAllVUS();
    } else if (diseaseCheckbox.checked) {
        filterAllDiseaseVars();
        // Reset disease dropdown to default
        if (diseaseElement) {
            diseaseElement.value = "empty";
        }
    } else if (is_disease_specified) {
        filterSelectedDiseaseVars(selectedDisease);
    } else {
        resetMutTable();
    }
    
}

// function filterVariantTable({ clinsig = null, diseaseName = null, excludeEmptyDisease = false } = {}) {
//     const table = document.getElementById("mut-table");
//     const rows = table.getElementsByTagName("tr");

//     for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
//         const clinsigCell = rows[i].getElementsByTagName("td")[2]; // CLINSIG
//         const diseaseCell = rows[i].getElementsByTagName("td")[7]; // Disease name

//         const clinsigMatch = clinsig ? clinsigCell.textContent.trim() === clinsig : true;
//         const diseaseMatch = diseaseName ? diseaseCell.textContent.trim() === diseaseName : true;
//         const excludeEmptyMatch = excludeEmptyDisease ? diseaseCell.textContent.trim() !== "" : true;

//         if (clinsigMatch && diseaseMatch && excludeEmptyMatch) {
//             rows[i].style.display = ""; // Show matching rows
//         } else {
//             rows[i].style.display = "none"; // Hide non-matching rows
//         }
//     }
// }

// function toggleDiseaseSpecific() {
//     const vusCheckbox = document.getElementById('vusCheckbox');
//     const diseaseCheckbox = document.getElementById('disvarCheckbox');

//     if (vusCheckbox.checked && diseaseCheckbox.checked) {
//         filterVUSAndDiseaseVars();
//     } else if (diseaseCheckbox.checked) {
//         filterDiseaseVars();
//     } else if (vusCheckbox.checked) {
//         filterVUS();
//     } else {
//         resetMutTable(); // Clear effect when both are unchecked
//     }
// }

function filterVUSAndDiseaseVars(disease_label) {
    const table = document.getElementById("mut-table");
    const rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
        const clinsigCell = rows[i].getElementsByTagName("td")[2]; // CLINSIG
        const diseaseCell = rows[i].getElementsByTagName("td")[7]; // Disease name
        if (disease_label === "") {
            if (clinsigCell.textContent.trim() === "VUS" && diseaseCell.textContent.trim() !== "") {
                rows[i].style.display = ""; // Show rows matching both criteria
            } else {
                rows[i].style.display = "none";
            }
        } else {
            if (clinsigCell.textContent.trim() === "VUS" && diseaseCell.textContent.trim() === disease_label) {
                rows[i].style.display = ""; // Show rows matching both criteria
            } else {
                rows[i].style.display = "none";
            }
        }
        
    }
}


function filterAllDiseaseVars() {
    const table = document.getElementById("mut-table");
    const rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
        const diseaseCell = rows[i].getElementsByTagName("td")[7]; // disease name
        if (diseaseCell && diseaseCell.textContent.trim() === "") {
            rows[i].style.display = "none"; // Hide rows with empty disease
        } else {
            rows[i].style.display = ""; // Show rows with non-empty disease
        }
    }
}

function filterSelectedDiseaseVars(disease_name) {
    const table = document.getElementById("mut-table");
    const rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
        const diseaseCell = rows[i].getElementsByTagName("td")[7]; // disease name
        if (diseaseCell && diseaseCell.textContent.trim() !== disease_name) {
            rows[i].style.display = "none"; // Hide unselected variants
        } else {
            rows[i].style.display = ""; // Show variants for selected disease
        }
    }
}

function filterAllVUS() {
    const table = document.getElementById("mut-table");
    const rows = table.getElementsByTagName("tr");

    for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
        const clinsigCell = rows[i].getElementsByTagName("td")[2]; // CLINSIG
        if (clinsigCell.textContent.trim() === "VUS") {
            rows[i].style.display = ""; // Show VUS rows
        } else {
            rows[i].style.display = "none";
        }
    }
}


function resetMutTable() {
    const table = document.getElementById("mut-table");
    const rows = table.getElementsByTagName("tr");
    
    for (let i = 1; i < rows.length; i++) { // Start from 1 to skip the header row
        rows[i].style.display = "";
    }
}

function clickMut(trDiv) {
    var variantID = $(trDiv).attr("id").slice(4);
    // console.log('Click:' + variantID);
    if (variantID === mutHighlighted) return;
    if (mutHighlighted !== undefined) $("#mut-" + mutHighlighted).css("background-color", mutOriginalColor);
    $("#mut-selected").text($(trDiv).find("td:eq(1)").text());
    if (currentSelectedVariant) {
        document.getElementById(currentSelectedVariant).classList.remove('table-primary');
    }
    
    // Highlight the clicked row
    trDiv.classList.add('table-primary');
    currentSelectedVariant = trDiv.id;

    var rowNumber = $(trDiv).parent().children().index($(trDiv));
    if (rowNumber % 2 === 0) mutOriginalColor = "rgba(0, 0, 0, 0.05)";
    else mutOriginalColor = "rgba(0, 0, 0, 0)";
    mutHighlighted = variantID;
    // $("#mut-" + variantID).css("background-color", "#fdb462");
    
    const uniprotID = trDiv.cells[0].textContent;
    const aaChange = trDiv.cells[1].textContent;
    console.log(uniprotID);

    const position = extractResiduePosition(aaChange); // From AA change (e.g., "p.Arg123Gln" → 123)
    const diseaseName = trDiv.cells[5].textContent;
    const clnsig = trDiv.cells[2].textContent;
    const mondoId = trDiv.cells[4].textContent;
    console.log(clnsig);
    console.log(position);
    // Highlight the residue on the protein visualization
    highlightResidue(position, clnsig);
    // fetchVariantData(uniprotID, aaChange);
    showPredictionResult(uniprotID, aaChange);
}


function fetchVariantData(uniprotID, aaChange) {
    
    $.ajax({
        url: `${aaChange}`,
        type: 'GET',
        dataType: 'json',
        success: function(response) {
            // Highlight residue (using position from response)
            // highlightResidue(response.variant.position);
            console.log(response.variant)
            console.log(response.message)
            // Display the plot
            displayVariantPlot(response.plot, response.variant);
        },
        error: function(xhr, status, error) {
            console.error("Error loading variant data:", error);
            // console.error("Error loading variant data:", status, error);
            console.log("Response:", xhr.responseText);
            // console.log("Status code:", xhr.status);
        }
    });
}

// function displayVariantPlot(plotData, variant) {
//     console.log('Display variant prediction result');
//     console.log(variant);
//     // Remove previous plot if exists
//     if (currentPredPlotContainer) {
//         currentPredPlotContainer.remove();
//     }
//     console.log(variant)
//     // Create container for plot
//     currentPredPlotContainer = $('<div>', {
//         id: 'variant-pred-plot',
//         class: 'mt-4 p-3 bg-white border rounded'
//     }).insertAfter('#variant-plot');
    
//     // Add title
//     $('<h5>', {
//         text: `Analysis for ${variant.id}`,
//         class: 'mb-3'
//     }).appendTo(currentPredPlotContainer);
    
//     // Add the plot image
//     $('<img>', {
//         src: `data:image/png;base64,${plotData}`,
//         class: 'img-fluid',
//         alt: 'Variant distribution plot'
//     }).appendTo(currentPredPlotContainer);
    
//     // Add variant details
//     let details = $('<div>', { class: 'mt-3' }).appendTo(currentPredPlotContainer);
//     // $('<p>', { html: `<strong>Clinical Significance:</strong> ${variant.clnsig}` }).appendTo(details);
//     // $('<p>', { html: `<strong>Disease:</strong> ${variant.disease_name || 'Not specified'}` }).appendTo(details);
// }

// Global variable to track current plot
let currentPredPlot = undefined;

// function showVariantPlot(variantId) {
//     // Show loading state
//     const currentPredPlotContainer = document.getElementById('plot-container');
//     currentPredPlotContainer.style.display = 'block';
//     document.getElementById('kde-plot').innerHTML = '<p>Loading...</p>';
    
//     // Fetch and render plot
//     fetch(`${variantId}`)
//         .then(response => response.json())
//         .then(figJson => {
//             // Update title
//             document.getElementById('plot-title').textContent = 
//                 `Distribution for ${variantId}`;
            
//             // Destroy previous plot if exists
//             if (currentPredPlot) {
//                 Plotly.purge('kde-plot');
//             }
            
//             // Render new plot
//             currentPredPlot = Plotly.newPlot(
//                 'kde-plot', 
//                 figJson.data, 
//                 figJson.layout
//             );
//         })
//         .catch(error => {
//             console.error('Error loading plot:', error);
//             document.getElementById('kde-plot').innerHTML = 
//                 '<p class="text-danger">Failed to load plot</p>';
//         });
// }


function showPredictionResult(uniprotID, aaChange) {
    // const resultContainer = document.getElementById('result-container');
    const plotContainer = document.getElementById('plot-container');
    const plotElement = document.getElementById('kde-plot');
    const tableContainer = document.getElementById('disease-table-container')
    const diseasesTable = document.getElementById('diseases-table');

    // Clear and show container
    // resultContainer.style.display = 'block';
    plotElement.innerHTML = '<div class="spinner-border text-primary"></div>';
    plotContainer.style.display = 'block';
    tableContainer.style.display = 'block';
    // diseasesTable.innerHTML = '<tr><td colspan="2" class="text-center py-2">Loading...</td></tr>';
    // console.log(tableContainer);
    const url = `${aaChange}/`;

    fetch(url)
        .then(response => response.json())
        .then(data => {
            if (!data.has_pred) {
                plotElement.innerHTML = `<div class="alert alert-warning">${data.message}</div>`;
                diseasesTable.innerHTML = '';
                return;
            }
            // console.log(data)
            // console.log(data.variant.aa_change)
            // Create description line above the plot
            let descriptionText = '';
            if (data.submitted_disease) {
                descriptionText = `
                    <div class="mb-2 text-start fs-6">
                        <strong>Submitted disease:</strong> ${data.submitted_disease}<br>
                        <strong>Predicted score:</strong> ${data.target_dis_score}
                    </div>`;
            }
            // Create image element
            const img = document.createElement('img');
            // img.src = data.plot_url;
            img.src = "data:image/png;base64," + data.plot_base64;
            img.alt = `Disease score distribution for ${data.variant.aa_change}`;
            img.className = 'img-fluid';
            img.style.maxWidth = '100%';
            img.style.height = 'auto';
            img.style.display = 'block';

            // Calculate height based on container width and aspect ratio
            // const updateSize = () => {
            //     const containerWidth = plotElement.clientWidth;
            //     const calculatedHeight = containerWidth / data.aspect_ratio;
            //     plotElement.style.height = `${Math.min(calculatedHeight, 400)}px`;
            // };

            img.onload = () => {
                // plotElement.innerHTML = '';
                plotElement.innerHTML = descriptionText;
                plotElement.appendChild(img);
                // updateSize();
                // Add timestamp to prevent caching issues
                // img.src = `${data.plot_url}`;
                // window.addEventListener('resize', updateSize);
            };
             // Diseases table
            // diseasesTable.innerHTML = '<tr> <th>Disease</th> </tr>'
            // console.log(data.diseases);
            diseasesTable.innerHTML = `
                <tr> 
                    <th>Disease Name</th>
                    <th>Score</th> 
                </tr>` +  
                data.diseases.map(disease => `
                    <tr>
                        <td class="small">${disease[0]}</td> 
                        <td class="small">${disease[1]}</td> 
                    </tr>
                `).join(''); 
                
            img.onerror = () => {
                plotElement.innerHTML = '<div class="alert alert-danger">Failed to load image</div>';
            };
        })
        .catch(error => {
            // resultContainer.innerHTML = `<div class="alert alert-danger">Error: ${error.message}</div>`;
            plotElement.innerHTML = `<div class="alert alert-danger">Error: ${error.message}</div>`;
            diseasesTable.innerHTML = `<div class="alert alert-danger">Error: ${error.message}</div>`;
            // diseasesTable.innerHTML = ''
        });
}

// function clickMut(row) {
//     // Remove highlight from previously selected row
//     if (currentSelectedVariant) {
//         document.getElementById(currentSelectedVariant).classList.remove('table-primary');
//     }
    
//     // Highlight the clicked row
//     row.classList.add('table-primary');
//     currentSelectedVariant = row.id;
    
//     // Extract variant data from the row
//     const position = extractResiduePosition(row.cells[1].textContent); // From AA change (e.g., "p.Arg123Gln" → 123)
//     const diseaseName = row.cells[5].textContent;
//     const clnsig = row.cells[2].textContent;
//     const mondoId = row.cells[4].textContent;
    
//     // Highlight the residue on the protein visualization
//     highlightResidue(position, clnsig);
    
// }


function extractResiduePosition(aaChange) {
    // Extract residue number from AA change string (e.g., "p.Arg123Gln" → 123)
    const match = aaChange.match(/\d+/);
    return match ? parseInt(match[0]) : null;
}

function highlightResidue(resNum, clnsig) {
    // Clear previous highlights
    d3.selectAll(".variant-highlight").remove();
    d3.selectAll(".pathogenic-highlight").remove();
    
    if (!resNum) return;
    
    // Get visualization dimensions
    const residueWidth = containerWidth / protLength;
    
    // Determine color based on clinical significance
    const clnsigLabel = clnsig.toLowerCase()
    const color = clnsigLabel.includes('pathogenic') ? pathogenicColor : 
        clnsigLabel.includes('vus') ? vusColor : benignColor;
    // Add highlight
    // console.log('highlight residue');
    // console.log(color);
    mainSvgContainer.append("rect")
        .attr("class", "variant-highlight")
        .attr("x", (resNum - 1) * residueWidth)
        .attr("y", 0)
        .attr("width", 1.5 * residueWidth)
        .attr("height", 20)
        .attr("fill", color)
        .append("title")
        .text(`Position: ${resNum} | ${clnsig}`);
}


function displayDiseaseInfo(position, diseaseName, clnsig, mondoId) {
    // Create or update disease info container
    let infoContainer = document.getElementById('disease-info-container');
    
    if (!infoContainer) {
        infoContainer = document.createElement('div');
        infoContainer.id = 'disease-info-container';
        infoContainer.className = 'mt-3 p-3 bg-light border rounded';
        document.querySelector('#variant-plot').parentNode.appendChild(infoContainer);
    }
    
    // Build HTML content
    let html = `<h5>Selected Residue: ${position}</h5>`;
    html += `<div class="row">`;
    html += `  <div class="col-md-6"><strong>Clinical Significance:</strong> ${clnsig}</div>`;
    html += `  <div class="col-md-6"><strong>Disease:</strong> ${diseaseName || 'Not specified'}</div>`;
    
    if (mondoId && mondoId !== "None") {
        html += `  <div class="col-12 mt-2"><strong>MONDO ID:</strong> `;
        html += `    <a href="http://purl.obolibrary.org/obo/${mondoId.replace(':', '_')}" target="_blank">${mondoId}</a>`;
        html += `  </div>`;
    }
    
    html += `</div>`;
    
    infoContainer.innerHTML = html;
}

// Add this CSS to your stylesheet
{/* <style>
.table-primary {
    background-color: #cfe2ff !important;
}
.residue-highlight {
    opacity: 0.8;
    transition: all 0.2s ease;
}
.residue-highlight:hover {
    opacity: 1;
    stroke-width: 2px !important;
}
#disease-info-container {
    transition: all 0.3s ease;
}
</style> */}