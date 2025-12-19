const sheet = $('#nameSheet').data('sheet');

$(function() {

    window.modalWindow = new CreateModal();
    modalWindow.firstTools();
    window.navButton = new ButtonNav();

    if (sheet === 'examination_working'){
        window.tableExaminationWorking = new CreateTable('master', 'tab_1', 'ExaminationWorking',
            'editDel', 12, 0, 'yes', 'fio');
        window.slaveMemberCommissionExamination = new CreateTable('slave', 'tab_2', 'MemberCommissionExamination',
            'del', 12, 0, 'no', 'no_matter');
        window.tableEditMemberCommissionExaminationInner = new CreateTable('master', 'tab_3', 'EditMemberCommissionExaminationInner',
            'editDel', 12, 0, 'no', 'no_matter');
        window.tableEditMemberCommissionExaminationOuter = new CreateTable('master', 'tab_4', 'EditMemberCommissionExaminationOuter',
            'editDel', 12, 0, 'no', 'no_matter');

        tableExaminationWorking.showTable();
        slaveMemberCommissionExamination.showTable();
        tableEditMemberCommissionExaminationInner.showTable();
        tableEditMemberCommissionExaminationOuter.showTable();

    }

    if (sheet === 'risks_page'){
        window.tableThemeRisksList = new CreateTable('master', 'tab_1', 'ThemeRisksList',
            'editDel', 12, 0, 'yes', 'name_theme_risks_list');
        window.slaveRisksList = new CreateTable('slave', 'tab_2', 'RisksList',
            'editDel', 12, 0, 'yes', 'name_risks_list');
        window.slaveRisksListEvent = new CreateTable('slave', 'tab_3', 'RisksListEvent',
            'editDel', 12, 0, 'no', 'no_matter');
        window.tableCardRisksListEvent = new CreateTable('master', 'tab_4', 'CardRisksListEvent',
            'edit', 12, 0, 'yes', 'name_dangerous_event');
        window.slaveEventForDivPos = new CreateTable('slave', 'tab_5', 'EventForDivPos',
            'none', 25, 0, 'no', 'no_matter');
        window.tableMemberCommissionRisk = new CreateTable('master', 'tab_7', 'MemberCommissionRisk',
            'edit', 25, 0, 'no', 'no_matter');

        tableThemeRisksList.showTable();
        slaveRisksList.showTable();
        slaveRisksListEvent.showTable();
        tableCardRisksListEvent.showTable();
        slaveEventForDivPos.showTable();
        tableMemberCommissionRisk.showTable();

        navButton.exportCardEvent();
        navButton.importEvenRisk();
        navButton.exportManagementPlane();

    }

    if (sheet === 'manufacture_factory'){
        window.tableManufactureFactory = new CreateTable('master', 'tab_1', 'ManufactureFactory',
            'editDel', 12, 0, 'yes', 'name_factory');
        window.slaveMeasuresInFactory = new CreateTable('slave', 'tab_2', 'MeasuresInFactory',
            'del', 12, 0, 'no', 'no_matter');
        window.tableSafetyMeasures = new CreateTable('master', 'tab_3', 'SafetyMeasures',
            'editDel', 12, 0, 'no', 'no_matter');

        tableManufactureFactory.showTable();
        tableSafetyMeasures.showTable();
        slaveMeasuresInFactory.showTable();

    }

    if (sheet === 'admission_order_config'){
        window.tableSTDAdmissionOrder = new CreateTable('master', 'tab_1', 'STDAdmissionOrder',
            'editDel', 12, 0, 'yes', 'name_order');
        window.tableSTDEnumerationWork = new CreateTable('master', 'tab_2', 'STDEnumerationWork',
            'editDel', 12, 0, 'yes', 'name_work');
        window.slaveMemberCommissionOrder = new CreateTable('slave', 'tab_3', 'MemberCommissionOrder',
            'edit', 12, 0, 'no', 'no_matter');

        tableSTDAdmissionOrder.showTable();
        tableSTDEnumerationWork.showTable();
        slaveMemberCommissionOrder.showTable();
        
        navButton.exportAdmissionOrder();

    }

    if (sheet === 'admission_order'){
        window.tableAdmissionOrder = new CreateTable('master', 'tab_1', 'AdmissionOrder',
            'editDel', 12, 0, 'yes', 'name_order');
        window.slaveFactoryInOrder = new CreateTable('slave', 'tab_2', 'FactoryInOrder',
            'none', 12, 0, 'yes', 'name_factory');
        window.slaveMeasuresInFactory = new CreateTable('slave', 'tab_3', 'MeasuresInFactory',
            'none', 12, 0, 'yes', 'name_factory');

        tableAdmissionOrder.showTable();
        slaveFactoryInOrder.showTable();
        slaveMeasuresInFactory.showTable();
        navButton.exportAdmissionOrder();

    }

    if (sheet === 'company_contractor'){
        window.tableCompanyContractor = new CreateTable('master', 'tab_1', 'CompanyContractor',
            'editDel', 12, 0, 'yes', 'name_company');
        window.slaveWorkingCompany = new CreateTable('slave', 'tab_2', 'WorkingCompany',
            'editDel', 12, 0, 'no', 'no_matter');
        window.tableAllPositionCompany = new CreateTable('master', 'tab_3', 'AllPositionCompany',
            'editDel', 12, 0, 'no', 'no_matter');

        tableCompanyContractor.showTable();
        slaveWorkingCompany.showTable();
        tableAllPositionCompany.showTable();

    }

    if (sheet === 'programme_learning_cfg'){
        window.tableInstructionWPD = new CreateTable('master', 'tab_1', 'InstructionWPD',
            'none', 20, 0, 'yes', 'name_instruction');

        window.slaveInstructionWPDForDivPos = new CreateTable('slave', 'tab_2', 'InstructionWPDForDivPos',
            'none', 15, 0, 'no', 'name_instruction');

        window.tableInstructionNTD = new CreateTable('master', 'tab_3', 'InstructionNTD',
            'none', 20, 0, 'yes', 'name_instruction');

        window.slaveInstructionNTDForDivPos = new CreateTable('slave', 'tab_4', 'InstructionNTDForDivPos',
            'none', 15, 0, 'no', 'name_instruction');

        tableInstructionWPD.showTable();
        slaveInstructionWPDForDivPos.showTable();
        tableInstructionNTD.showTable();
        slaveInstructionNTDForDivPos.showTable();

    }

    if (sheet === 'programme_learning'){
        window.tableSubject = new CreateTable('master', 'tab_1', 'Subject',
            'none', 12, 0, 'yes', 'name_subject');

        window.slaveProgramme = new CreateTable('slave', 'tab_2', 'ProgrammeLearning',
            'editDel', 20, 0, 'yes', 'name_programme');

        window.slaveMemberCommissionProgramme = new CreateTable('slave', 'tab_3', 'MemberCommissionProgramme',
            'edit', 20, 0, 'no', 'no_matter');

        window.slaveListPositionInProgramme = new CreateTable('slave', 'tab_4', 'ListPositionInProgramme',
            'none', 30, 0, 'no', 'no matter');

        window.slaveThemeInProgramme = new CreateTable('slave', 'tab_5', 'ThemeInProgramme',
            'edit', 20, 0, 'yes', 'id_std_theme_inst_wpd');

        window.slaveTimeInstructionInTheme = new CreateTable('slave', 'tab_6', 'TimeInstructionInTheme',
            'editDel', 20, 0, 'no', 'no matter');


        tableSubject.showTable();
        slaveProgramme.showTable();
        slaveMemberCommissionProgramme.showTable();
        slaveListPositionInProgramme.showTable();
        slaveThemeInProgramme.showTable();
        slaveTimeInstructionInTheme.showTable();
        navButton.exportProgrammeLearning();
        navButton.autoCalculateTimeInstruction();
        navButton.autoMixInstructionInProgramme();
        navButton.exportProgrammeInstruction();
        navButton.exportProgrammeAssert();

    }

    if (sheet === 'instruction'){
        window.tableInstructionWPD = new CreateTable('master', 'tab_1', 'InstructionWPD',
            'editDel', 30, 0, 'yes', 'name_instruction');

        window.slaveQuestionInstruction = new CreateTable('slave', 'tab_2', 'QuestionInstruction',
            'editDel', 10, 0, 'no', 'question');

        window.tableInstructionNTD = new CreateTable('master', 'tab_3', 'InstructionNTD',
            'editDel', 30, 0, 'yes', 'name_instruction');

        window.tableMemberInstructionCommission= new CreateTable('master', 'tab_4', 'MemberInstructionCommission',
            'edit', 10, 0, 'no', 'no matter');

        tableInstructionWPD.showTable();
        slaveQuestionInstruction.showTable();
        tableInstructionNTD.showTable();
        tableMemberInstructionCommission.showTable();
        navButton.exportListInstruction();
        navButton.editInstruction();

    }

    if (sheet === 'training_courses'){
        window.tableTrainingCourses = new CreateTable('master', 'tab_1', 'TrainingCourses',
            'editDel', 20, 0, 'yes', 'name_training_courses');
        window.slaveCoursesAllPosition = new CreateTable('slave', 'tab_2', 'CoursesAllPosition',
            'none', 20, 0, 'no', 'no matter');
        window.slaveKeyTrainingCourses = new CreateTable('slave', 'tab_3', 'KeyTrainingCourses',
            'editDel', 20, 0, 'no', 'no matter');

        tableTrainingCourses.showTable();
        slaveCoursesAllPosition.showTable();
        slaveKeyTrainingCourses.showTable();

    }

    if (sheet === 'working_courses'){
        window.tableDivision = new CreateTable('master', 'tab_1', 'Division',
            'none', 20, 0, 'yes', 'division');
        window.slaveWorkingTraining = new CreateTable('slave', 'tab_2', 'WorkingTraining',
            'none', 20, 0, 'yes', 'fio');
        window.slaveWorkingCourses = new CreateTable('slave', 'tab_3', 'WorkingCourses',
            'none', 20, 0, 'no', 'no matter');

        tableDivision.showTable();
        slaveWorkingTraining.showTable();
        slaveWorkingCourses.showTable();
        navButton.refreshCourses();
        navButton.importWorkingCourses();
        navButton.exportWorkingCourses();

    }

    if (sheet === 'instruction_theme'){
        window.tableInstructionThemeWPD = new CreateTable('master', 'tab_1', 'STDThemeInstWPD',
            'editDel', 30, 0, 'no', 'no matter');

        tableInstructionThemeWPD.showTable();
        navButton.exportListInstruction();
        navButton.editInstruction();

    }

    if (sheet === 'instruction_registration'){
        window.tableInstructionWPD = new CreateTable('master', 'tab_1', 'InstructionWPD',
            'no', 30, 0, 'no', 'no matter');

        window.tableJournalInstructionPWD = new CreateTable('master', 'tab_2', 'JournalInstructionPWD',
            'del', 30, 0, 'no', 'no matter');

        tableInstructionWPD.showTable();
        tableJournalInstructionPWD.showTable();
        navButton.exportRegistrationInstruction();
        navButton.exportDeliveryInstruction();
        navButton.exportAcquaintanceInstruction();

    }

    if (sheet === 'fixtures'){
        window.tableDivision = new CreateTable('master', 'tab_1', 'Division',
            'none', 15, 0, 'yes', 'division');

        window.tableMemberCommissionFixture = new CreateTable('master', 'tab_2', 'MemberCommissionFixture',
            'del', 10, 0, 'no', 'no matter');

        window.slaveFixtures = new CreateTable('slave', 'tab_3', 'Fixtures',
            'editDel', 20, 0, 'no', 'no matter');

        window.tableJournalFixtures= new CreateTable('master', 'tab_4', 'JournalFixtures',
            'editDel', 15, 0, 'no', 'matter');

        slaveFixtures.showTable();
        tableMemberCommissionFixture.showTable();
        tableDivision.showTable();
        tableJournalFixtures.showTable();
        navButton.exportJournalFixtures();
        navButton.exportListFixture();

    }

    if (sheet === 'isolate'){
        window.tableDivision = new CreateTable('master', 'tab_1', 'Division',
            'none', 15, 0, 'yes', 'division');

        window.tableMemberCommissionFixture = new CreateTable('master', 'tab_2', 'MemberCommissionFixture',
            'del', 10, 0, 'no', 'no matter');

        window.slaveIsolate = new CreateTable('slave', 'tab_3', 'Isolate',
            'editDel', 20, 0, 'no', 'no matter');

        window.tableJournalIsolate= new CreateTable('master', 'tab_4', 'JournalIsolate',
            'editDel', 15, 0, 'no', 'matter');

        slaveIsolate.showTable();
        tableMemberCommissionFixture.showTable();
        tableDivision.showTable();
        tableJournalIsolate.showTable();
        navButton.exportJournalIsolate();
        navButton.exportListFixture();

    }

    if (sheet === 'subject'){
        window.tableSubject = new CreateTable('master', 'tab_1', 'Subject',
            'editDel', 32, 0, 'yes', 'name_subject');

        window.slaveSubjectDiv = new CreateTable('slave', 'tab_2', 'SubjectDiv',
            'none', 15, 0, 'no', 'no matter');

        tableSubject.showTable();
        slaveSubjectDiv.showTable();

    }
    if (sheet === 'division'){

        window.tableDivision = new CreateTable('master', 'tab_1', 'Division',
            'editDel', 32, 0, 'yes', 'division');

        window.slaveDivPosition = new CreateTable('slave', 'tab_2', 'DivPosition',
            'edit', 15, 0, 'no', 'no matter');

        window.tableAllPosition = new CreateTable('master', 'tab_3', 'AllPosition',
            'editDel', 15, 0, 'no', 'no matter');

        tableDivision.showTable();
        tableAllPosition.showTable();
        slaveDivPosition.showTable();
    }
    if (sheet === 'root'){
        window.tableUser = new CreateTable('master', 'tab_1', 'User',
            'editDel', 30, 0, 'no', 'login');

        tableUser.showTable();
        navButton.importWorking();
        navButton.importSizGroup();
        navButton.importTab();
        navButton.importActivity();
        navButton.exportInfoWorking();
        navButton.updateListInstruction();
    }
    if (sheet === 'working'){
        window.tableWorking = new CreateTable('master', 'tab_1', 'Working',
            'editDel', 25, 0, 'yes', 'fio');

        window.slaveWorkingPosition = new CreateTable('slave', 'tab_2', 'WorkingPosition',
            'edit', 10, 0, 'no', 'no matter');

        window.tableMemberCommissionExamGraphics = new CreateTable('master', 'tab_3', 'MemberCommissionExamGraphics',
            'edit', 20, 0, 'no', 'no matter');

        tableWorking.showTable();
        tableMemberCommissionExamGraphics.showTable();
        slaveWorkingPosition.showTable();
        tableWorking.getAdditionalInfoHead();
        navButton.exportInfoWorking();
        navButton.exportExamDate();
        navButton.exportListWorking();

    }

    if (sheet === 'group_siz'){
        window.tableGroupSiz = new CreateTable('master', 'tab_1', 'GroupSiz',
            'editDel', 40, 0, 'yes', 'name_group_siz');

        window.tableAllSiz = new CreateTable('master', 'tab_3', 'AllSiz',
            'editDel', 15, 0, 'no', 'no matter');

        window.slaveSizInGroup = new CreateTable('slave', 'tab_2', 'SizInGroup',
            'edit', 15, 0, 'no', 'no matter');

        tableGroupSiz.showTable();
        tableAllSiz.showTable();
        slaveSizInGroup.showTable();

    }

    if (sheet === 'in_ikar'){
        window.tableWorkingIkar = new CreateTable('master', 'tab_1', 'WorkingIkar',
            'none', 20, 0, 'yes', 'fio');

        window.slaveSizInGroupIkar = new CreateTable('slave', 'tab_2', 'SizInGroup',
            'none', 15, 0, 'no', 'no matter');

        window.slavetableInIkar = new CreateTable('slave', 'tab_3', 'InIkar',
            'editDel', 10, 0, 'no', 'no matter');

        slavetableInIkar.showTable();
        tableWorkingIkar.showTable();
        slaveSizInGroupIkar.showTable();
        navButton.importIkar();
        navButton.recognizeSIZ();
        navButton.exportPresenceSIZ();
        navButton.exportOrderSIZ();
        navButton.exportYearSIZ();
        navButton.exportCardSIZ();

    }

    if (sheet === 'certificate_siz'){
        window.tableCertificateSiz = new CreateTable('master', 'tab_1', 'CertificateSiz',
            'edit', 20, 0, 'no', 'no matter');

        tableCertificateSiz.showTable();

    }

    if (sheet === 'replace_siz'){
        window.tableGroupSizToReplace = new CreateTable('master', 'tab_1', 'GroupSizToReplace',
            'no', 20, 0, 'yes', 'id_siz');

        window.slavetableReplacementSiz= new CreateTable('slave', 'tab_2', 'ReplacementSiz',
            'no', 20, 0, 'no', 'no matter');

        tableGroupSizToReplace.showTable();
        slavetableReplacementSiz.showTable();

    }

    if (sheet === 'neiro_network'){
        window.tableNeuralLayer = new CreateTable('master', 'tab_1', 'NeuralLayer',
            'editDel', 20, 0, 'yes', 'name_layer');
        window.slaveNeuralLearn = new CreateTable('slave', 'tab_2', 'NeuralLearn',
            'editDel', 25, 0, 'no', 'no matter');

        tableNeuralLayer.showTable();
        slaveNeuralLearn.showTable();
        navButton.inputLearnNetwork();
        navButton.trainingNeural();
        navButton.exportKeyNeural();
        navButton.clearKeyNeural();
        navButton.clearNeuralLearn();

    }

    if (sheet === 'link_downloads'){
        window.tableLinkDownloads = new CreateTable('master', 'tab_1', 'LinkDownloads',
            'del', 25, 0, 'yes', 'name_file');

        tableLinkDownloads.showTable();
    }

});
function alignOnClickColumnRow (nameTableInBase) {
    if (nameTableInBase === 'ThemeRisksList' && sheet === 'risks_page'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveRisksList.idMaster = $(this).parent().data('id');
            slaveRisksList.getDataTable();
            slaveRisksListEvent.idMaster = NaN;
            slaveRisksListEvent.getDataTable();
            // $('#test').text(nameTableInBase + ' ' + idMaster);
        });
    }

    if (nameTableInBase === 'CardRisksListEvent' && sheet === 'risks_page'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            // $('#test').text(nameTableInBase + ' ' + $(this).parent().data('id'));
            slaveEventForDivPos.idMaster = $(this).parent().data('id');
            slaveEventForDivPos.getDataTable();
        });
    }

    if (nameTableInBase === 'RisksList' && sheet === 'risks_page'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveRisksListEvent.idMaster = $(this).parent().data('id');
            slaveRisksListEvent.getDataTable();
        });
    }

    if (nameTableInBase === 'STDEnumerationWork' && sheet === 'admission_order_config'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveMemberCommissionExamination.idMaster = $(this).parent().data('id');
            slaveMemberCommissionOrder.getDataTable();
        });
    }
    if (nameTableInBase === 'ExaminationWorking' && sheet === 'examination_working'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveMemberCommissionExamination.idMaster = $(this).parent().data('id');
            slaveMemberCommissionExamination.getDataTable();
        });
    }
    if (nameTableInBase === 'ManufactureFactory' && sheet === 'manufacture_factory'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveMeasuresInFactory.idMaster = $(this).parent().data('id');
            slaveMeasuresInFactory.getDataTable();
        });
    }
    if (nameTableInBase === 'CompanyContractor' && sheet === 'company_contractor'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveWorkingCompany.idMaster = $(this).parent().data('id');
            slaveWorkingCompany.getDataTable();
        });
    }

    if (nameTableInBase === 'ProgrammeLearning' && sheet === 'programme_learning'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            let idMaster = $(this).parent().data('id');
            slaveListPositionInProgramme.idMaster = idMaster;
            slaveListPositionInProgramme.getDataTable();
            slaveThemeInProgramme.idMaster = idMaster;
            slaveThemeInProgramme.getDataTable();
            slaveMemberCommissionProgramme.idMaster = idMaster;
            slaveMemberCommissionProgramme.getDataTable();
            slaveTimeInstructionInTheme.idMaster = NaN;
            slaveTimeInstructionInTheme.getDataTable();
        });
    }
    if (nameTableInBase === 'ThemeInProgramme' && sheet === 'programme_learning'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveTimeInstructionInTheme.idMaster = $(this).parent().data('id');
            slaveTimeInstructionInTheme.getDataTable();
        });
    }

    if (nameTableInBase === 'AdmissionOrder' && sheet === 'admission_order'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveFactoryInOrder.idMaster = $(this).parent().data('id');
            slaveFactoryInOrder.getDataTable();
            slaveMeasuresInFactory.idMaster = NaN;
            slaveMeasuresInFactory.getDataTable();
        });
    }
    if (nameTableInBase === 'Subject' && sheet === 'programme_learning'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveProgramme.idMaster = $(this).parent().data('id');
            slaveProgramme.getDataTable();
            slaveListPositionInProgramme.idMaster = NaN;
            slaveListPositionInProgramme.getDataTable();
            slaveMemberCommissionProgramme.idMaster = NaN;
            slaveMemberCommissionProgramme.getDataTable();
        });
    }

    // if (nameTableInBase === 'Programme' && sheet === 'programme_learning'){
    //     $('.changeSlave' + nameTableInBase).on('click', function () {
    //         slaveInstructionInProgramme.idMaster = $(this).parent().data('id');
    //         slaveInstructionInProgramme.getDataTable();
    //     });
    // }

    if (nameTableInBase === 'InstructionWPD' && sheet === 'programme_learning_cfg'){
        // $('#test').text(nameTableInBase);
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveInstructionWPDForDivPos.idMaster = $(this).parent().data('id');
            slaveInstructionWPDForDivPos.getDataTable();
        });
    }

    if (nameTableInBase === 'InstructionNTD' && sheet === 'programme_learning_cfg'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveInstructionNTDForDivPos.idMaster = $(this).parent().data('id');
            slaveInstructionNTDForDivPos.getDataTable();
        });
    }

    if (nameTableInBase === 'InstructionWPD' && sheet === 'instruction'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveQuestionInstruction.idMaster = $(this).parent().data('id');
            slaveQuestionInstruction.getDataTable();
        });
    }

    if (nameTableInBase === 'InstructionNTD' && sheet === 'instruction'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveQuestionInstruction.idMaster = $(this).parent().data('id');
            slaveQuestionInstruction.getDataTable();
        });
    }

    // if (nameTableInBase === 'ThemeProgrammeLearning' && sheet === 'programme_learning'){
    //     $('.changeSlave' + nameTableInBase).on('click', function () {
    //         slaveInstructionInThemeProgramme.idMaster = $(this).parent().data('id');
    //         slaveInstructionInThemeProgramme.getDataTable();
    //     });
    // }

    if (nameTableInBase === 'GroupSizToReplace'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slavetableReplacementSiz.idMaster = $(this).parent().data('id');
            slavetableReplacementSiz.getDataTable();
        });
    }

    if (nameTableInBase === 'NeuralLayer'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveNeuralLearn.idMaster = $(this).parent().data('id');
            slaveNeuralLearn.getDataTable();
        });
    }

    if (nameTableInBase === 'Subject' && sheet === 'subject'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveSubjectDiv.idMaster = $(this).parent().data('id');
            slaveSubjectDiv.getDataTable();
        });
    }

    if (nameTableInBase === 'TrainingCourses' && sheet === 'training_courses'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            let idMaster = $(this).parent().data('id');
            slaveCoursesAllPosition.idMaster = idMaster;
            slaveCoursesAllPosition.getDataTable();
            slaveKeyTrainingCourses.idMaster = idMaster;
            slaveKeyTrainingCourses.getDataTable();
        });
    }

    if (nameTableInBase === 'Division' && sheet === 'working_courses'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveWorkingTraining.idMaster = $(this).parent().data('id');
            slaveWorkingTraining.getDataTable();
        });
    }

    if (nameTableInBase === 'WorkingTraining' && sheet === 'working_courses'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveWorkingCourses.idMaster = $(this).parent().data('id');
            slaveWorkingCourses.getDataTable();
        });
    }

    if (nameTableInBase === 'Division' && sheet === 'fixtures'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveFixtures.idMaster = $(this).parent().data('id');
            slaveFixtures.getDataTable();
        });
    }

    if (nameTableInBase === 'Division' && sheet === 'isolate'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveIsolate.idMaster = $(this).parent().data('id');
            slaveIsolate.getDataTable();
        });
    }

    if (nameTableInBase === 'Division' && sheet === 'division'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveDivPosition.idMaster = $(this).parent().data('id');
            slaveDivPosition.getHeadName();
            slaveDivPosition.getDataTable();
        });
    }

    if (nameTableInBase === 'LinkDownloads'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            tableLinkDownloads.idMaster = $(this).parent().data('id');
            tableLinkDownloads.downloads();
        });
    }

    if (nameTableInBase === 'WorkingIkar'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            let idMaster = $(this).parent().data('id');
            slaveSizInGroupIkar.idMaster = idMaster;
            slaveSizInGroupIkar.getHeadName();
            slaveSizInGroupIkar.getDataTable();
            slavetableInIkar.idMaster = idMaster;
            slavetableInIkar.getHeadName();
            slavetableInIkar.getDataTable();
        });
    }

    if (nameTableInBase === 'Working'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            let idMaster = $(this).parent().data('id');
            tableWorking.idMaster = idMaster;
            tableWorking.getAdditionalInfo();
            slaveWorkingPosition.idMaster = idMaster;
            slaveWorkingPosition.getHeadName();
            slaveWorkingPosition.getDataTable()
        });
    }

    if (nameTableInBase === 'GroupSiz'){
        $('.changeSlave' + nameTableInBase).on('click', function () {
            slaveSizInGroup.idMaster = $(this).parent().data('id');
            slaveSizInGroup.getDataTable();
        });
    }
}