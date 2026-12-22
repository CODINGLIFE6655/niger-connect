// Variables globales
let allDoctors = [];
let selectedDoctorId = null;
let selectedDoctorsForDelete = [];

// Charger tous les médecins
async function loadAllDoctors() {
    try {
        const response = await fetch('/doctors/');
        allDoctors = await response.json();
        return allDoctors;
    } catch (error) {
        console.error('Erreur lors du chargement des médecins:', error);
        return [];
    }
}

// Charger les médecins pour le formulaire de modification
async function loadDoctorsForEdit() {
    const doctors = await loadAllDoctors();
    const select = document.getElementById('selectDoctorToEdit');
    const form = document.getElementById('editDoctorForm');
    const saveBtn = document.getElementById('saveEditBtn');
    
    select.innerHTML = '<option value="">-- Choisir un médecin --</option>';
    
    doctors.forEach(doctor => {
        const option = document.createElement('option');
        option.value = doctor.id;
        option.textContent = `Dr ${doctor.nom} ${doctor.prenom} - ${doctor.specialite}`;
        select.appendChild(option);
    });
    
    // Réinitialiser le formulaire
    form.style.display = 'none';
    saveBtn.style.display = 'none';
    selectedDoctorId = null;
    
    // Écouter les changements de sélection
    select.addEventListener('change', function() {
        if (this.value) {
            selectedDoctorId = parseInt(this.value);
            const doctor = doctors.find(d => d.id === selectedDoctorId);
            if (doctor) {
                fillEditForm(doctor);
                form.style.display = 'block';
                saveBtn.style.display = 'block';
            }
        } else {
            form.style.display = 'none';
            saveBtn.style.display = 'none';
        }
    });
}

// Remplir le formulaire de modification
function fillEditForm(doctor) {
    document.getElementById('editNom').value = doctor.nom;
    document.getElementById('editPrenom').value = doctor.prenom;
    document.getElementById('editSpecialite').value = doctor.specialite;
    document.getElementById('editHospital').value = doctor.hospital;
    document.getElementById('editEtat').value = doctor.etat;
    
    // Afficher la photo actuelle si elle existe
    const currentPhotoDiv = document.getElementById('editCurrentPhoto');
    const currentPhotoImg = document.getElementById('editCurrentPhotoImg');
    if (doctor.photo) {
        currentPhotoImg.src = `/static/images/${doctor.photo}`;
        currentPhotoDiv.style.display = 'block';
    } else {
        currentPhotoDiv.style.display = 'none';
    }
    
    // Réinitialiser les checkboxes
    const jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
    jours.forEach(jour => {
        const checkbox = document.getElementById(`editHoraire${jour}`);
        checkbox.checked = doctor.horaires && doctor.horaires.includes(jour);
    });
    
    // Réinitialiser le champ photo
    document.getElementById('editPhoto').value = '';
    document.getElementById('editNewPhotoPreview').style.display = 'none';
}

// Aperçu de la nouvelle photo pour la modification
document.addEventListener('DOMContentLoaded', function() {
    const editPhotoInput = document.getElementById('editPhoto');
    if (editPhotoInput) {
        editPhotoInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                if (file.size > 5 * 1024 * 1024) {
                    alert('Le fichier est trop volumineux. Taille maximale: 5MB');
                    e.target.value = '';
                    return;
                }
                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('editNewPhotoPreview');
                    const previewImg = document.getElementById('editNewPhotoPreviewImg');
                    previewImg.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(file);
            } else {
                document.getElementById('editNewPhotoPreview').style.display = 'none';
            }
        });
    }
});

// Charger les médecins pour la suppression
async function loadDoctorsForDelete() {
    const doctors = await loadAllDoctors();
    const container = document.getElementById('deleteDoctorsList');
    const confirmDiv = document.getElementById('deleteConfirmation');
    const confirmBtn = document.getElementById('confirmDeleteBtn');
    const cancelBtn = document.getElementById('cancelDeleteBtn');
    
    container.innerHTML = '';
    confirmDiv.style.display = 'none';
    confirmBtn.style.display = 'none';
    cancelBtn.style.display = 'none';
    selectedDoctorsForDelete = [];
    
    if (doctors.length === 0) {
        container.innerHTML = '<div class="alert alert-info text-center"><i class="bi bi-info-circle me-2"></i>Aucun médecin disponible</div>';
        const confirmDiv = document.getElementById('deleteConfirmation');
        const confirmBtn = document.getElementById('confirmDeleteBtn');
        const cancelBtn = document.getElementById('cancelDeleteBtn');
        confirmDiv.style.display = 'none';
        confirmBtn.style.display = 'none';
        cancelBtn.style.display = 'none';
        return;
    }
    
    doctors.forEach(doctor => {
        const div = document.createElement('div');
        div.className = 'form-check mb-2';
        div.innerHTML = `
            <input class="form-check-input" type="checkbox" value="${doctor.id}" id="deleteDoctor${doctor.id}">
            <label class="form-check-label" for="deleteDoctor${doctor.id}">
                <strong>Dr ${doctor.nom} ${doctor.prenom}</strong> - ${doctor.specialite}
            </label>
        `;
        container.appendChild(div);
        
        // Écouter les changements
        const checkbox = div.querySelector('input[type="checkbox"]');
        checkbox.addEventListener('change', function() {
            updateDeleteSelection();
        });
    });
}

// Mettre à jour la sélection pour la suppression
function updateDeleteSelection() {
    const checkboxes = document.querySelectorAll('#deleteDoctorsList input[type="checkbox"]:checked');
    selectedDoctorsForDelete = Array.from(checkboxes).map(cb => parseInt(cb.value));
    
    const confirmDiv = document.getElementById('deleteConfirmation');
    const confirmBtn = document.getElementById('confirmDeleteBtn');
    const cancelBtn = document.getElementById('cancelDeleteBtn');
    
    if (selectedDoctorsForDelete.length > 0) {
        const count = selectedDoctorsForDelete.length;
        const text = count === 1 
            ? `Voulez-vous vraiment supprimer le médecin sélectionné ?`
            : `Voulez-vous vraiment supprimer les ${count} médecins sélectionnés ?`;
        
        document.getElementById('deleteConfirmationText').textContent = text;
        confirmDiv.style.display = 'block';
        confirmBtn.style.display = 'inline-block';
        cancelBtn.style.display = 'inline-block';
    } else {
        confirmDiv.style.display = 'none';
        confirmBtn.style.display = 'none';
        cancelBtn.style.display = 'none';
    }
}

// Réinitialiser le formulaire d'ajout quand le modal est fermé
document.addEventListener('DOMContentLoaded', function() {
    const addModal = document.getElementById('addDoctorModal');
    if (addModal) {
        addModal.addEventListener('hidden.bs.modal', function() {
            document.getElementById('addDoctorForm').reset();
            document.getElementById('addPhotoPreview').style.display = 'none';
        });
    }
});

// Aperçu de la photo pour l'ajout
document.addEventListener('DOMContentLoaded', function() {
    const addPhotoInput = document.getElementById('addPhoto');
    if (addPhotoInput) {
        addPhotoInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                if (file.size > 5 * 1024 * 1024) {
                    alert('Le fichier est trop volumineux. Taille maximale: 5MB');
                    e.target.value = '';
                    return;
                }
                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('addPhotoPreview');
                    const previewImg = document.getElementById('addPhotoPreviewImg');
                    previewImg.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(file);
            } else {
                document.getElementById('addPhotoPreview').style.display = 'none';
            }
        });
    }
});

// Gérer le formulaire d'ajout
document.addEventListener('DOMContentLoaded', function() {
    const addForm = document.getElementById('addDoctorForm');
    if (addForm) {
        addForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const nom = document.getElementById('addNom').value.trim();
            const prenom = document.getElementById('addPrenom').value.trim();
            const specialite = document.getElementById('addSpecialite').value.trim();
            const hospital = document.getElementById('addHospital').value.trim();
            const etat = document.getElementById('addEtat').value;
            const photoFile = document.getElementById('addPhoto').files[0];
            
            // Récupérer les horaires sélectionnés
            const jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
            const horaires = jours.filter(jour => {
                const checkbox = document.getElementById(`addHoraire${jour}`);
                return checkbox && checkbox.checked;
            });
            
            if (horaires.length === 0) {
                alert('Veuillez sélectionner au moins un jour pour les horaires.');
                return;
            }
            
            const submitBtn = addForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Enregistrement...';
            
            try {
                // Créer FormData pour l'upload de fichier
                const formData = new FormData();
                formData.append('nom', nom);
                formData.append('prenom', prenom);
                formData.append('specialite', specialite);
                formData.append('hospital', hospital);
                formData.append('horaires', JSON.stringify(horaires));
                formData.append('etat', etat);
                if (photoFile) {
                    formData.append('photo', photoFile);
                }
                
                const response = await fetch('/doctors/', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const result = await response.json();
                    alert('Médecin ajouté avec succès !');
                    // Fermer le modal et recharger la page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('addDoctorModal'));
                    modal.hide();
                    window.location.reload();
                } else {
                    const error = await response.json();
                    alert('Erreur: ' + (error.detail || 'Impossible d\'ajouter le médecin'));
                }
            } catch (error) {
                console.error('Erreur:', error);
                alert('Une erreur s\'est produite lors de l\'ajout du médecin.');
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalText;
            }
        });
    }
    
    // Gérer le formulaire de modification
    const saveEditBtn = document.getElementById('saveEditBtn');
    if (saveEditBtn) {
        saveEditBtn.addEventListener('click', async function() {
            if (!selectedDoctorId) return;
            
            const nom = document.getElementById('editNom').value.trim();
            const prenom = document.getElementById('editPrenom').value.trim();
            const specialite = document.getElementById('editSpecialite').value.trim();
            const hospital = document.getElementById('editHospital').value.trim();
            const etat = document.getElementById('editEtat').value;
            const photoFile = document.getElementById('editPhoto').files[0];
            
            // Récupérer les horaires sélectionnés
            const jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
            const horaires = jours.filter(jour => {
                const checkbox = document.getElementById(`editHoraire${jour}`);
                return checkbox && checkbox.checked;
            });
            
            if (horaires.length === 0) {
                alert('Veuillez sélectionner au moins un jour pour les horaires.');
                return;
            }
            
            const originalText = saveEditBtn.innerHTML;
            saveEditBtn.disabled = true;
            saveEditBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Modification...';
            
            try {
                // Créer FormData pour l'upload de fichier
                const formData = new FormData();
                formData.append('nom', nom);
                formData.append('prenom', prenom);
                formData.append('specialite', specialite);
                formData.append('hospital', hospital);
                formData.append('horaires', JSON.stringify(horaires));
                formData.append('etat', etat);
                
                // Si une nouvelle photo est sélectionnée, l'ajouter
                if (photoFile) {
                    formData.append('photo', photoFile);
                    formData.append('keep_photo', 'false');
                } else {
                    // Garder l'ancienne photo
                    formData.append('keep_photo', 'true');
                }
                
                const response = await fetch(`/doctors/${selectedDoctorId}`, {
                    method: 'PUT',
                    body: formData
                });
                
                if (response.ok) {
                    alert('Médecin modifié avec succès !');
                    // Fermer le modal et recharger la page
                    const modal = bootstrap.Modal.getInstance(document.getElementById('editDoctorModal'));
                    modal.hide();
                    window.location.reload();
                } else {
                    const error = await response.json();
                    alert('Erreur: ' + (error.detail || 'Impossible de modifier le médecin'));
                }
            } catch (error) {
                console.error('Erreur:', error);
                alert('Une erreur s\'est produite lors de la modification du médecin.');
            } finally {
                saveEditBtn.disabled = false;
                saveEditBtn.innerHTML = originalText;
            }
        });
    }
    
    // Gérer la confirmation de suppression
    const confirmDeleteBtn = document.getElementById('confirmDeleteBtn');
    if (confirmDeleteBtn) {
        confirmDeleteBtn.addEventListener('click', async function() {
            if (selectedDoctorsForDelete.length === 0) return;
            
            const originalText = confirmDeleteBtn.innerHTML;
            confirmDeleteBtn.disabled = true;
            confirmDeleteBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Suppression...';
            
            try {
                const response = await fetch('/doctors/', {
                    method: 'DELETE',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ids: selectedDoctorsForDelete})
                });
                
                if (response.ok) {
                    const result = await response.json();
                    // Fermer le modal
                    const modal = bootstrap.Modal.getInstance(document.getElementById('deleteDoctorModal'));
                    modal.hide();
                    
                    // Vérifier si tous les médecins ont été supprimés
                    const remainingDoctors = await loadAllDoctors();
                    if (remainingDoctors.length === 0) {
                        alert('Aucun médecin disponible. Tous les médecins ont été supprimés.');
                    } else {
                        alert(`${result.count} médecin(s) supprimé(s) avec succès !`);
                    }
                    
                    // Recharger la page
                    window.location.reload();
                } else {
                    const error = await response.json();
                    alert('Erreur: ' + (error.detail || 'Impossible de supprimer les médecins'));
                }
            } catch (error) {
                console.error('Erreur:', error);
                alert('Une erreur s\'est produite lors de la suppression.');
            } finally {
                confirmDeleteBtn.disabled = false;
                confirmDeleteBtn.innerHTML = originalText;
            }
        });
    }
    
    // Gérer l'annulation de suppression
    const cancelDeleteBtn = document.getElementById('cancelDeleteBtn');
    if (cancelDeleteBtn) {
        cancelDeleteBtn.addEventListener('click', function() {
            // Décocher toutes les cases
            const checkboxes = document.querySelectorAll('#deleteDoctorsList input[type="checkbox"]');
            checkboxes.forEach(cb => cb.checked = false);
            selectedDoctorsForDelete = [];
            updateDeleteSelection();
        });
    }
});
