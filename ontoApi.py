from flask import Flask, jsonify, request
from flask_cors import CORS, cross_origin
from owlready2 import get_ontology, sync_reasoner, destroy_entity
import os

app = Flask(__name__)
onto = get_ontology("data/WorkingOnto.owl").load()

@app.route("/infer-candidature", methods=['POST'])
@cross_origin()
def infer_new_candidate_instance():
    data = request.json
    
    mention_mapping = {
        'MentionTresBien': onto.TresBien,
        'MentionAssezBien': onto.AssezBien,
        'MentionBien': onto.Bien,
        'MentionPassable': onto.Passable
    }
    
    serie_bac_mapping = {
        'S': onto.SerieScientifique,
        'L': onto.SerieLitteraire,
        'T': onto.SerieTechnique
    }
    
    codeMention = data['baccalaureat']['mention']
    codeSerieBac = data['baccalaureat']['serieBac']
    try:
        with onto:
            serie_bac = serie_bac_mapping[codeSerieBac]("serie_bac")
            etudiant = onto.Etudiant(f"Etudiant_{data['etudiant']['id']}")
            baccalaureat = onto.Baccalaureat(f"Baccalaureat_{data['baccalaureat']['id']}")
            candidature = onto.Candidature(f"Candidature_{data['candidatureId']}")
            filiere_informatique = onto.FiliereInformatique("Filiere_Informatique")
            resultat = onto.Resultat(f"Resultat_{data['resultat']['id']}")
            baccalaureat.aResultat = [resultat]
            baccalaureat.aSerie = [serie_bac]
            resultat.noteMath = float(data['resultat']['note_math'])
            candidature.concerneFiliere = [filiere_informatique]
            etudiant.aCandidature = candidature
            candidature.soumisePar = etudiant
            etudiant.nom = [data['etudiant']['nom']]
            etudiant.prenom = [data['etudiant']['prenom']]
            etudiant.possedeBaccalaureat = [baccalaureat]
            mention_bac = mention_mapping[codeMention]("mention_bac")
            baccalaureat.aMention = mention_bac
            sync_reasoner()
            priority_classes = [
            onto.CandidaturePTE,
            onto.CandidaturePE,
            onto.CandidaturePM,
            onto.CandidaturePF
        ]
            

            candidature_type = None
            for cls in candidature.is_a:
                if cls in priority_classes:
                    candidature_type = cls.name
                    break
                if(candidature_type is None):
                    candidature_type = "CandidatureNC"
            
            destroy_entity(candidature)
            destroy_entity(etudiant)
            destroy_entity(baccalaureat)
            destroy_entity(resultat)
            destroy_entity(mention_bac)
            destroy_entity(serie_bac)
        
        return jsonify(candidature_type), 200
    
    except KeyError as e:
        return jsonify(f"An error occured: {e}"), 400
    