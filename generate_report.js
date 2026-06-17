const fs = require('fs');
const XLSX = require('xlsx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
        AlignmentType, HeadingLevel, BorderStyle, WidthType, ShadingType, PageBreak } = require('docx');

// ============================================================================
// LECTURE DES DONNÉES RÉELLES
// ============================================================================

console.log("\n📊 Chargement des données...");

// Lire les fichiers Excel
const metricsWorkbook = XLSX.readFile('outputs/business_metrics.xlsx');
const metricsSheet = metricsWorkbook.Sheets[metricsWorkbook.SheetNames[0]];
const metricsData = XLSX.utils.sheet_to_json(metricsSheet)[0];

const segmentsWorkbook = XLSX.readFile('outputs/segment_summary.xlsx');
const segmentsSheet = segmentsWorkbook.Sheets[segmentsWorkbook.SheetNames[0]];
const segmentsData = XLSX.utils.sheet_to_json(segmentsSheet);

const resultsWorkbook = XLSX.readFile('outputs/customer_segmentation_results.xlsx');
const resultsSheet = resultsWorkbook.Sheets[resultsWorkbook.SheetNames[0]];
const resultsData = XLSX.utils.sheet_to_json(resultsSheet);

console.log(`✓ Données chargées: ${metricsData.total_customers} clients, ${segmentsData.length} segments`);

// Calculer les statistiques RFM
const rfmSegments = {};
resultsData.forEach(row => {
  const seg = row.Segment_RFM || 'Unknown';
  rfmSegments[seg] = (rfmSegments[seg] || 0) + 1;
});

// Trier les segments par nombre de clients
const topRfmSegments = Object.entries(rfmSegments)
  .sort((a, b) => b[1] - a[1])
  .slice(0, 5);

// Fonction helper pour formater les nombres
const formatNumber = (num) => num.toLocaleString('en-US', { maximumFractionDigits: 0 });
const formatCurrency = (num) => '$' + formatNumber(num);
const formatPercent = (num) => num.toFixed(1) + '%';

// Date du rapport
const reportDate = new Date().toLocaleDateString('fr-FR', { year: 'numeric', month: 'long', day: 'numeric' });

// ============================================================================
// CONFIGURATION DU DOCUMENT
// ============================================================================

const BLUE = "1E88E5";
const LIGHT_BLUE = "D5E8F0";
const GRAY = "F5F5F5";
const BORDER_COLOR = "CCCCCC";

const border = { style: BorderStyle.SINGLE, size: 1, color: BORDER_COLOR };
const borders = { top: border, bottom: border, left: border, right: border };

// ============================================================================
// CRÉATION DU DOCUMENT
// ============================================================================

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: "Arial", size: 24 }
      }
    },
    paragraphStyles: [
      {
        id: "Heading1",
        name: "Heading 1",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 480, after: 240 }, outlineLevel: 0 }
      },
      {
        id: "Heading2",
        name: "Heading 2",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 28, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 360, after: 180 }, outlineLevel: 1 }
      },
      {
        id: "Heading3",
        name: "Heading 3",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 26, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 2 }
      }
    ]
  },
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [
          {
            level: 0,
            format: "bullet",
            text: "•",
            alignment: AlignmentType.LEFT,
            style: {
              paragraph: {
                indent: { left: 720, hanging: 360 }
              }
            }
          }
        ]
      }
    ]
  },
  sections: [{
    properties: {
      page: {
        size: {
          width: 12240,
          height: 15840
        },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    children: [
      // ======================================================================
      // PAGE DE TITRE
      // ======================================================================
      new Paragraph({
        children: [new TextRun({ text: "RAPPORT DE SEGMENTATION CLIENT", size: 48, bold: true, color: BLUE })],
        alignment: AlignmentType.CENTER,
        spacing: { before: 2880, after: 240 }
      }),
      new Paragraph({
        children: [new TextRun({ text: "Analyse et Recommandations Stratégiques", size: 28, color: "666666" })],
        alignment: AlignmentType.CENTER,
        spacing: { after: 960 }
      }),
      new Paragraph({
        children: [new TextRun({ text: reportDate, size: 24, color: "666666" })],
        alignment: AlignmentType.CENTER,
        spacing: { after: 1920 }
      }),

      new PageBreak(),

      // ======================================================================
      // RÉSUMÉ EXÉCUTIF
      // ======================================================================
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("RÉSUMÉ EXÉCUTIF")]
      }),

      new Paragraph({
        children: [new TextRun(
          `Cette analyse porte sur ${formatNumber(metricsData.total_customers)} clients ayant effectué ${formatNumber(metricsData.total_transactions)} transactions. ` +
          `L'objectif est d'identifier les différents segments de clientèle et de proposer des stratégies commerciales ciblées pour maximiser la rentabilité.`
        )],
        spacing: { after: 240 }
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Métriques Clés")]
      }),

      // Table des métriques
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [4680, 4680],
        rows: [
          new TableRow({
            children: [
              new TableCell({
                borders,
                width: { size: 4680, type: WidthType.DXA },
                shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun({ text: "Métrique", bold: true })] })]
              }),
              new TableCell({
                borders,
                width: { size: 4680, type: WidthType.DXA },
                shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun({ text: "Valeur", bold: true })] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Revenu total")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatCurrency(metricsData.total_revenue))] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Volume total")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatNumber(metricsData.total_cbm) + " CBM")] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Nombre de clients")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatNumber(metricsData.total_customers))] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Valeur moyenne par client")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatCurrency(metricsData.avg_customer_value))] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Valeur moyenne par commande")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatCurrency(metricsData.avg_order_value))] })]
              })
            ]
          }),
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun("Taux de rétention")] })]
              }),
              new TableCell({
                borders, width: { size: 4680, type: WidthType.DXA },
                shading: { fill: GRAY, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun(formatPercent(metricsData.retention_rate))] })]
              })
            ]
          })
        ]
      }),

      new Paragraph({ text: "", spacing: { after: 360 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Principe de Pareto")]
      }),

      new Paragraph({
        children: [new TextRun({
          text: `Le top 20% des clients (${formatNumber(metricsData.pareto_customers)} clients) génère ${formatPercent(metricsData.pareto_pct)} du revenu total (${formatCurrency(metricsData.pareto_revenue)}).`,
          bold: true
        })],
        spacing: { after: 240 }
      }),

      new Paragraph({
        children: [new TextRun("Cette concentration élevée confirme l'importance de protéger et développer la relation avec les meilleurs clients.")],
        spacing: { after: 480 }
      }),

      new PageBreak(),

      // ======================================================================
      // SEGMENTATION DES CLIENTS
      // ======================================================================
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("SEGMENTATION DES CLIENTS")]
      }),

      new Paragraph({
        children: [new TextRun(`L'analyse a identifié ${segmentsData.length} segments principaux basés sur la fréquence d'achat, le revenu généré, la récence et le volume expédié :`)],
        spacing: { after: 360 }
      }),

      // Générer dynamiquement les sections pour chaque segment
      ...segmentsData.flatMap((segment, index) => {
        const segmentPctClients = (segment.Nb_Clients / metricsData.total_customers * 100);
        const segmentPctRevenue = (segment.Revenu_Total / metricsData.total_revenue * 100);

        // Déterminer la stratégie en fonction du segment
        let strategyTitle = "";
        let strategyIcon = "";
        let strategies = [];

        if (segment.SEGMENT_NAME.includes("VIP") || segment.SEGMENT_NAME.includes("High Volume")) {
          strategyTitle = "STRATÉGIE VIP";
          strategyIcon = "🌟";
          strategies = [
            "Service client dédié (account manager)",
            "Tarifs préférentiels volume (5-10% réduction)",
            "Priorité de chargement garantie",
            "Reporting mensuel personnalisé",
            "Programme de fidélité avec points"
          ];
        } else if (segment.SEGMENT_NAME.includes("Occasional")) {
          strategyTitle = "STRATÉGIE DÉVELOPPEMENT";
          strategyIcon = "🌱";
          strategies = [
            "Communication régulière (newsletter mensuelle)",
            "Éducation sur les services disponibles",
            "Offres promotionnelles saisonnières",
            "Programme de parrainage avec bonus",
            "Objectif : augmenter la fréquence d'achat"
          ];
        } else {
          strategyTitle = "STRATÉGIE PERSONNALISÉE";
          strategyIcon = "🎯";
          strategies = [
            "Analyse approfondie des besoins",
            "Communication ciblée",
            "Offres adaptées au profil"
          ];
        }

        return [
          new Paragraph({
            heading: HeadingLevel.HEADING_2,
            children: [new TextRun(`${index + 1}. ${segment.SEGMENT_NAME.toUpperCase()}`)]
          }),

          new Table({
            width: { size: 9360, type: WidthType.DXA },
            columnWidths: [3120, 3120, 3120],
            rows: [
              new TableRow({
                children: [
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun({ text: "Nombre", bold: true })] })]
                  }),
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun({ text: "% Clients", bold: true })] })]
                  }),
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun({ text: "% Revenu", bold: true })] })]
                  })
                ]
              }),
              new TableRow({
                children: [
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun(formatNumber(segment.Nb_Clients) + " clients")] })]
                  }),
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun(formatPercent(segmentPctClients))] })]
                  }),
                  new TableCell({
                    borders, width: { size: 3120, type: WidthType.DXA },
                    margins: { top: 120, bottom: 120, left: 180, right: 180 },
                    children: [new Paragraph({ children: [new TextRun({ text: formatPercent(segmentPctRevenue), bold: true })] })]
                  })
                ]
              })
            ]
          }),

          new Paragraph({ text: "", spacing: { after: 240 } }),

          new Paragraph({
            children: [new TextRun({ text: "Caractéristiques :", bold: true })],
            spacing: { after: 120 }
          }),

          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            children: [new TextRun(`Fréquence moyenne : ${segment.Freq_Moyenne.toFixed(1)} commandes`)]
          }),
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            children: [new TextRun(`Revenu moyen par client : ${formatCurrency(segment.Revenu_Moyen)}`)]
          }),
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            children: [new TextRun(`Volume moyen : ${segment.Volume_Total / segment.Nb_Clients > 0 ? (segment.Volume_Total / segment.Nb_Clients).toFixed(1) : '0'} CBM`)]
          }),
          new Paragraph({
            numbering: { reference: "bullets", level: 0 },
            children: [new TextRun(`Récence moyenne : ${segment.Recence_Moyenne.toFixed(0)} jours`)]
          }),

          new Paragraph({ text: "", spacing: { after: 240 } }),

          new Paragraph({
            children: [new TextRun({ text: `${strategyIcon} ${strategyTitle} :`, bold: true, size: 26 })],
            spacing: { after: 120 }
          }),

          ...strategies.map(strategy =>
            new Paragraph({
              numbering: { reference: "bullets", level: 0 },
              children: [new TextRun(strategy)]
            })
          ),

          new Paragraph({ text: "", spacing: { after: 480 } })
        ];
      }),

      new PageBreak(),

      // ======================================================================
      // ANALYSE RFM
      // ======================================================================
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("ANALYSE RFM DÉTAILLÉE")]
      }),

      new Paragraph({
        children: [new TextRun("La segmentation RFM (Récence, Fréquence, Montant) permet une granularité plus fine. Voici les 5 principaux segments RFM :")],
        spacing: { after: 240 }
      }),

      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [6240, 3120],
        rows: [
          new TableRow({
            children: [
              new TableCell({
                borders, width: { size: 6240, type: WidthType.DXA },
                shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun({ text: "Segment RFM", bold: true })] })]
              }),
              new TableCell({
                borders, width: { size: 3120, type: WidthType.DXA },
                shading: { fill: LIGHT_BLUE, type: ShadingType.CLEAR },
                margins: { top: 120, bottom: 120, left: 180, right: 180 },
                children: [new Paragraph({ children: [new TextRun({ text: "Nombre de clients", bold: true })] })]
              })
            ]
          }),
          ...topRfmSegments.map(([segmentName, count], idx) =>
            new TableRow({
              children: [
                new TableCell({
                  borders, width: { size: 6240, type: WidthType.DXA },
                  shading: idx % 2 === 1 ? { fill: GRAY, type: ShadingType.CLEAR } : undefined,
                  margins: { top: 120, bottom: 120, left: 180, right: 180 },
                  children: [new Paragraph({ children: [new TextRun(segmentName)] })]
                }),
                new TableCell({
                  borders, width: { size: 3120, type: WidthType.DXA },
                  shading: idx % 2 === 1 ? { fill: GRAY, type: ShadingType.CLEAR } : undefined,
                  margins: { top: 120, bottom: 120, left: 180, right: 180 },
                  children: [new Paragraph({ children: [new TextRun(formatNumber(count))] })]
                })
              ]
            })
          )
        ]
      }),

      new Paragraph({ text: "", spacing: { after: 480 } }),

      new PageBreak(),

      // ======================================================================
      // RECOMMANDATIONS
      // ======================================================================
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("RECOMMANDATIONS PRIORITAIRES")]
      }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Actions Immédiates (0-30 jours)")]
      }),

      new Paragraph({
        children: [new TextRun({ text: "1. Protéger les clients VIP", bold: true })],
        spacing: { after: 120 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Assigner un account manager dédié aux clients à forte valeur")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Appel de courtoisie pour renforcer la relation")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Négocier des tarifs préférentiels basés sur le volume")]
      }),

      new Paragraph({ text: "", spacing: { after: 240 } }),

      new Paragraph({
        children: [new TextRun({ text: "2. Réactiver les clients inactifs", bold: true })],
        spacing: { after: 120 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Identifier les clients avec récence > 90 jours")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Lancer une campagne de réactivation ciblée")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Offre spéciale : 10-15% de réduction sur la prochaine expédition")]
      }),

      new Paragraph({ text: "", spacing: { after: 360 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Actions Court Terme (1-3 mois)")]
      }),

      new Paragraph({
        children: [new TextRun({ text: "3. Développer les clients occasionnels", bold: true })],
        spacing: { after: 120 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Newsletter mensuelle avec insights du marché")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Programme de parrainage : 10% pour parraineur et filleul")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Formation sur l'optimisation logistique")]
      }),

      new Paragraph({ text: "", spacing: { after: 240 } }),

      new Paragraph({
        children: [new TextRun({ text: "4. Optimiser le pricing", bold: true })],
        spacing: { after: 120 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Tarification dynamique basée sur le volume")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Promotions pour remplir les conteneurs")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Analyse de la sensibilité au prix par segment")]
      }),

      new Paragraph({ text: "", spacing: { after: 360 } }),

      new Paragraph({
        heading: HeadingLevel.HEADING_2,
        children: [new TextRun("Métriques de Suivi")]
      }),

      new Paragraph({
        children: [new TextRun("Pour mesurer l'efficacité des actions, suivre mensuellement :")],
        spacing: { after: 120 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Taux de rétention des clients VIP (objectif : 95%)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Taux de réactivation des inactifs (objectif : 20%)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Fréquence moyenne des occasionnels (objectif : +50%)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Revenu moyen par client (objectif : +15%)")]
      }),
      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun("Taux de conversion des nouveaux clients")]
      }),

      new Paragraph({ text: "", spacing: { after: 480 } }),

      // ======================================================================
      // CONCLUSION
      // ======================================================================
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("CONCLUSION")]
      }),

      new Paragraph({
        children: [new TextRun("La segmentation client révèle des opportunités stratégiques majeures :")],
        spacing: { after: 240 }
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({
          text: `${formatNumber(metricsData.pareto_customers)} clients clés (${formatPercent(metricsData.pareto_customers / metricsData.total_customers * 100)}) génèrent ${formatPercent(metricsData.pareto_pct)} du revenu - ils doivent être prioritaires`,
          bold: true
        })]
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({
          text: `Potentiel de croissance significatif avec les clients occasionnels`,
          bold: true
        })]
      }),

      new Paragraph({
        numbering: { reference: "bullets", level: 0 },
        children: [new TextRun({
          text: `Taux de rétention actuel de ${formatPercent(metricsData.retention_rate)} - opportunité d'amélioration`,
          bold: true
        })]
      }),

      new Paragraph({ text: "", spacing: { after: 240 } }),

      new Paragraph({
        children: [new TextRun("En appliquant les stratégies recommandées de manière ciblée par segment, l'entreprise peut viser une croissance du revenu de 20-30% sur les 12 prochains mois.")],
        spacing: { after: 480 }
      })
    ]
  }]
});

// ============================================================================
// SAUVEGARDE DU DOCUMENT
// ============================================================================

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("outputs/Rapport_Segmentation_Client.docx", buffer);
  console.log("\n✓ Rapport exécutif créé: Rapport_Segmentation_Client.docx");
  console.log(`  - ${metricsData.total_customers} clients analysés`);
  console.log(`  - ${segmentsData.length} segments identifiés`);
  console.log(`  - Revenu total: ${formatCurrency(metricsData.total_revenue)}\n`);
}).catch(err => {
  console.error("❌ Erreur lors de la création du rapport:", err);
  process.exit(1);
});
