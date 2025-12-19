class ButtonNav {


    importEvenRisk() {
        $(".import_event_risk").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Обновляем данные по событиям рисков');
            let txt = '<p>Выберите файл для парсинга</p>';
            modalWindow.container.append( txt );

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but = $('.button_get_event_risk');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
        });

        $(".button_get_event_risk").on('change', function(){
            let send_file = $('#url_risk_access').val();
            let input = $('.button_get_event_risk')[0];

            if (input.files.length === 0) {
                return;
            }

            let myFormData = new FormData();
            myFormData.append('file', input.files[0]);
            myFormData.append('work_com', 'importRisks');

            $.ajax({
                url: send_file,
                type: 'POST',
                data: myFormData,
                processData: false,
                contentType: false,
                success: function(data) {
                    console.log('Успешная загрузка:', data);
                    modalWindow.showModal(false);
                },
                error: function(xhr, status, error) {
                    console.error('Ошибка загрузки:', error);
                }
            });
        });
    }


    exportCardEvent() {
        $(".link_export_card_identify").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Формируем карты идентификации опасностей');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование карт</p>\n';
            txt = txt + '<p>идентификации опасностей и оценки профессианальных рисков,</p>\n'+
                '<p>на основе данных из таблицы</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_risk_event').val();
                let exp_info = 'link_export_card_identify';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'work_com' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }


    exportManagementPlane() {
        $(".link_export_management_plane").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Формируем план управления рисками');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование плана</p>\n';
            txt = txt + '<p>управления рисками на основе расчетного показателя риска,</p>\n'+
                '<p>в план попадают события у которых этот показатель  больше 15</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_risk_event').val();
                let exp_info = 'link_export_management_plane';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'work_com' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }


    exportWorkingCourses() {
        $(".link_export_working_courses").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Обновляем обученность');
            let txt = '<p>После нажатия кнопки "Заявка" начнется формирование завки</p>\n';
            txt = txt + '<p>согласно потребности в следующем году,</p>\n'+
                '<p>после завершения файл появится в главном меню - файлы</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Заявка</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_courses').val();
                let exp_info = 'exportCourses';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }

    importWorkingCourses(){
        $(".link_import_working_courses").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Внимание!!!!!');
            let txt = '<p>При импорте курсов работников будут обновлены данные по:</p>\n';
            txt = txt + '<p>наличию пройденных курсов обучения</p>\n'+
                '<p></p>\n'+
                '<h2 style="color: red">Вы уверены что хотите продолжить???</h2>\n';

            modalWindow.container.append( txt );

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Прочитано</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);
            //Отправляем данные в таблицу для редакции
            $('#submit_modal').on('click', function (){
                modalWindow.clearModal();
                modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
                txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
                txt = txt + '<table><tr>\n';
                txt = txt + '<td>ФИО:</td>\n'+
                    '<td><input id="fio" type="text" class="quantity"  min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>Программа обучения:</td>\n'+
                    '<td><input id="prog" type="text" class="quantity"  min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>Учебный центр:</td>\n'+
                    '<td><input id="uc" type="text" class="quantity"  min="0" value="2"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>№ документа:</td>\n'+
                    '<td><input id="number" type="text" class="quantity" min="0" value="3"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr></table>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>Дата обучения:</td>\n'+
                    '<td><input id="dates" type="text" class="quantity" min="0" value="4"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr></table>\n';

                modalWindow.container.append( txt );

                $(".quantity").keypress(function (e) {
                    //if the letter is not digit then display error and don't type anything
                    let errmsg = $(this).next();
                    if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                        //display error message
                        $(errmsg).html("Digits Only").show().fadeOut("slow");
                        return false;
                    }
                });

                modalWindow.foot.append( '<button id="submit_modal1" class="submit" style="float: left;">Обновить</button>\n'+
                    '<button id="button_modal_close2" class="chancel" style="float: right;">Отмена</button>');

                $('#submit_modal1').on('click', function (){
                    let but=$('.button_import_working_courses');
                    but.val('');
                    but.click();
                    modalWindow.showModal(false);
                    return false;
                });

                //кнопка закрытия без сохранения
                $('#button_modal_close2').on('click', function () {
                    modalWindow.showModal(false);
                });

            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });

        });

        $(".button_import_working_courses").on('change',function(){
            let fio = $('#fio').val();
            let prog = $('#prog').val();
            let uc = $('#uc').val();
            let number = $('#number').val();
            let dates = $('#dates').val();
            let send_file = $('#url_send_file_courses').val();
            let input = $('.button_import_working_courses');
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'inf_import',
                'column_fio': fio,
                'column_prog': prog,
                'column_uc': uc,
                'column_number': number,
                'column_date': dates});
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_imp'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            })

        });
    }

    refreshCourses() {
        $(".link_refresh_courses").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Обновляем обученность');
            let txt = '<p>После нажатия кнопки "Обновить" вся обученность будет обновлена, </p>\n';
            txt = txt + '<p>согласно настроек для основных и смежных профессий</p>\n'+
                '<p>которые настроены на вкладке обучающие курсы</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Обновить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_action_courses').val();
                let exp_info = 'refreshCourses';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }

    autoCalculateTimeInstruction() {
        $(".link_auto_time_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Расчет времени на инструкции');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется автоматический расчет, </p>\n';
            txt = txt + '<p>времени на инструкции по программам. В автоматическом расчете</p>\n'+
                '<p>будут участвовать только те инструкции на против которых в графе "Автовремя"</p>\n'+
                '<p>проставлено "Да".</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Расчет</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_calculate_time').val();
                let exp_info = 'autoCalculateInstruction';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }

    autoMixInstructionInProgramme() {
        $(".link_mix_instruction_in_programme").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Обновление инструкций по программам');
            let txt = '<p>После нажатия кнопки начнется автоматическое распределение, </p>\n';
            txt = txt + '<p>инструкций по программам согласно их привязкам.</p>\n'+
                '<p>На эту процедуру необходимо некоторое время.</p>';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Обновить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_calculate_time').val();
                let exp_info = 'autoMixInstructionInProgramme';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                })
            })
        });
    }

    exportAcquaintanceInstruction() {
        $(".link_exp_acquaintance_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_journal').val();
                let exp_info = 'exportAcquaintanceInstruction';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }

                });
            })
        });
    }

    exportProgrammeInstruction() {
        $(".link_exp_programme_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_programme_instruction').val();
                let exp_info = 'exportProgrammeInstruction';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportProgrammeAssert() {
        $(".link_exp_programme_assert").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_programme_instruction').val();
                let exp_info = 'exportProgrammeAssert';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    editInstruction() {
        $(".link_edit_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Сквозное редактирование');
            let strDate = new Date().toISOString().slice(0,10);
            let txt = '<p>При сквозном редактировании меняется дата утверждения инструкций ИОТВ, ИОТП</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Дата утверждения:</td><td><input id="date_of_approval" type="date" class="quantity" ' +
                'min="0" value="'+strDate+'"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Заменить</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_edit_instruction').val();
                let exp_info = 'editInstruction';
                let date_of_approval = $('#date_of_approval').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'date_of_approval': date_of_approval}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportListInstruction() {
        $(".link_exp_enumeration_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_list_export_instruction').val();
                let exp_info = 'exportListInstruction';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportDeliveryInstruction(){
        $(".link_exp_delivery_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let strDate = new Date().toISOString().slice(0,10);
            let txt = '<p>Укажите начальную и конечную дату учета для экспорта:</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальная дата:</td><td><input id="begin_date" type="date" class="quantity" ' +
                'min="0" value="'+strDate+'"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Конечная дата:</td><td><input id="end_date" type="date" class="quantity" ' +
                'min="0" value="'+strDate+'"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_journal').val();
                let exp_info = 'exportDeliveryInstruction';
                let begin_date = $('#begin_date').val();
                let end_date = $('#end_date').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'begin_date': begin_date, 'end_date': end_date}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportRegistrationInstruction(){
        $(".link_exp_registration_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let strDate = new Date().toISOString().slice(0,10);
            let txt = '<p>Укажите начальную и конечную дату учета для экспорта:</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальная дата:</td><td><input id="begin_date" type="date" class="quantity" ' +
                'min="0" value="'+strDate+'"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Конечная дата:</td><td><input id="end_date" type="date" class="quantity" ' +
                'min="0" value="'+strDate+'"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_journal').val();
                let exp_info = 'exportRegistrationInstruction';
                let begin_date = $('#begin_date').val();
                let end_date = $('#end_date').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'begin_date': begin_date, 'end_date': end_date}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}

                })
            })
        });
    }

    updateListInstruction() {
        $(".link_update_list_instruction").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Наименование инструкции:</td>\n'+
                '<td><input id="name" type="text" class="quantity"  min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Номер инструкции:</td>\n'+
                '<td><input id="index" type="text" class="quantity"  min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Дата утверждения:</td>\n'+
                '<td><input id="date" type="text" class="quantity"  min="0" value="2"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal1" class="submit" style="float: left;">Обновить</button>\n'+
                '<button id="button_modal_close2" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal1').on('click', function (){
                $('.button_update_list_instruction').val('').click();
                // $('.button_update_list_instruction').click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });

        });

        $(".button_update_list_instruction").on('change',function(){
            let name = $('#name').val();
            let index = $('#index').val();
            let date = $('#date').val();
            let send_file = $('#url_send_file_list_inst').val();
            let input = $('.button_update_list_instruction');
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'inf_import',
                'column_name': name,
                'column_index': index,
                'column_date': date});
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_imp'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                        }
                        });
                    }, 5000);
                }
            })

        });

    }

    exportProgrammeLearning() {
        $(".link_exp_programme_learning").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_word').val();
                let exp_info = 'exportProgrammeLearning';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}

                })
            })
        });
    }


    exportListFixture() {
        $(".link_exp_list_fixtures").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_excel').val();
                let exp_info = 'exportListFixture';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });

    }

    exportAdmissionOrder(){
        $(".link_exp_admission_order").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт нарядов');
            let txt = '<p>Укажите начальный и конечный номер включительно наряда для экспорта:</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальный номер:</td><td><input id="begin_number" type="number" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Конечный номер:</td><td><input id="end_number" type="number" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_admission_order').val();
                let exp_info = 'exportAdmissionOrder';
                let begin_number = $('#begin_number').val();
                let end_number = $('#end_number').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'begin_number': begin_number,
                        'end_number': end_number}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportJournalIsolate(){
        $(".link_exp_journal_isolate").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>Укажите начальную и конечную дату испытаний для экспорта:</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальная дата:</td><td><input id="begin_date" type="date" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Конечная дата:</td><td><input id="end_date" type="date" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_excel').val();
                let exp_info = 'exportJournalIsolate';
                let begin_date = $('#begin_date').val();
                let end_date = $('#end_date').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'begin_date': begin_date, 'end_date': end_date}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    exportJournalFixtures(){
        $(".link_exp_journal_fixtures").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>Укажите начальную и конечную дату испытаний для экспорта:</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальная дата:</td><td><input id="begin_date" type="date" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Конечная дата:</td><td><input id="end_date" type="date" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_excel').val();
                let exp_info = 'exportJournalFixtures';
                let begin_date = $('#begin_date').val();
                let end_date = $('#end_date').val();
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info, 'begin_date': begin_date, 'end_date': end_date}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {}

                })
            })
        });
    }

    importActivity() {
        $('.link_import_activity').on('click', function() {
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Начальная строка с информацией:</td><td><input id="inf_row_begin" type="text" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Номера пунктов из акта:</td><td><input id="inf_point" type="text" class="quantity" ' +
                'min="0" value="3"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Срок устранения:</td><td><input id="inf_date" type="text" class="quantity" ' +
                'min="0" value="6"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but=$('.button_import_activity');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                // $('#test').text('sending');
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
        });

        $(".button_import_activity").on('change',function() {
            let send_file = $('#url_send_file_activity').val();
            let inf_row_begin = $('#inf_row_begin').val();
            let inf_point = $('#inf_point').val();
            let inf_date = $('#inf_date').val();
            let input = $('.button_import_activity');
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'inf_import',
                'inf_row_begin': inf_row_begin,
                'inf_point': inf_point,
                'inf_date': inf_date,});
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения обработки!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get progress'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            })
        })
    }

    exportKeyNeural() {
        $(".link_export_key_neural").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_excel').val();
                let exp_info = 'exportKeyNeural';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}

                })
            })
        });

    }

    clearKeyNeural() {
        $(".clear_neural_key_word").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Удаление ключевых слов');
            let txt = '<p>Вы уверены что хотите удалить все ключевые слова?</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Удаляем</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_clear_neural').val();
                let exp_info = 'clear_neural_key';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'action' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {
                        slaveNeuralInputKeyWord.getDataTable();
                    }
                })
            })
        });

    }

    clearNeuralLearn() {
        $(".clear_neural_mapping_learn").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Удаление соответствий');
            let txt = '<p>Вы уверены что хотите удалить все соответствия для обучения?</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Удаляем</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_clear_neural').val();
                let exp_info = 'clear_neural_learning';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'action': exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function () {
                        slaveNeuralLearn.getDataTable();
                    }
                })
            })
        });

    };


    exportExamDate() {
        $(".link_exp_exam_date").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование графика экзаменов, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_working').val();
                let exp_info = 'exportExamGraphics';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}


                })
            })
        });


    }; exportListWorking() {
        $(".link_exp_list_working").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование списка работников, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_working').val();
                let exp_info = 'exportListWorking';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}


                })
            })
        });


    };


    exportInfoWorking() {
        $(".link_exp_inf_working").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование файла, </p>\n';
            txt = txt + '<p>по окончании формирования, его можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_excel').val();
                let exp_info = 'exportInfoWorking';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {}


                })
            })
        });


    };

    importSizGroup() {
        $(".link_import_group_siz").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Внимание!!!!!');
            let txt = '<p>При импорте групп СИЗ будут обновлены данные по:</p>\n';
            txt = txt + '<p>стандартным СИЗ, группам СИЗ.</p>\n'+
                '<p>Это приведет к удалению информации по:</p>\n'+
                '<p>назначенным группам СИЗ работникам и т.д.</p>\n'+
                '<p>Данную операцию рекомендуется проводить один раз</p>\n'+
                '<p>при первоначальной настройке базы данных</p>\n'+
                '<p></p>\n'+
                '<h2 style="color: red">Вы уверены что хотите продолжить???</h2>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Прочитано</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);
            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });
            $('#submit_modal').on('click', function () {
                let but=$('.button_import_group_siz');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });
        });

        $(".button_import_group_siz").on('change',function(){
            let send_file = $('#url_send_file_siz').val();
            let input = $('.button_import_group_siz');
            let myFormData = new FormData();
            myFormData.append('file', input.prop('files')[0]);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');
            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get progress'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });
        });
    }

    importWorking(){
        $(".link_import_working").on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Внимание!!!!!');
            let txt = '<p>При импорте работников будут обновлены данные по:</p>\n';
            txt = txt + '<p>подразделениям, должностям, работникам.</p>\n'+
                '<p>Это приведет к удалению информации по:</p>\n'+
                '<p>размерам работников, привязке к группам СИЗ и т.д.</p>\n'+
                '<p>Данную операцию рекомендуется проводить один раз</p>\n'+
                '<p>при первоначальной настройке базы данных</p>\n'+
                '<p></p>\n'+
                '<h2 style="color: red">Вы уверены что хотите продолжить???</h2>\n';

            modalWindow.container.append( txt );

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Прочитано</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);
            //Отправляем данные в таблицу для редакции
            $('#submit_modal').on('click', function (){
                modalWindow.clearModal();
                modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
                txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
                txt = txt + '<table><tr>\n';
                txt = txt + '<td>Наименование подразделения:</td>\n'+
                    '<td><input id="div" type="text" class="quantity"  min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>Наименование должности:</td>\n'+
                    '<td><input id="pos" type="text" class="quantity"  min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>ФИО работника:</td>\n'+
                    '<td><input id="fio" type="text" class="quantity"  min="0" value="2"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr>\n';

                txt = txt + '<tr>\n';
                txt = txt + '<td>Табельный №:</td>\n'+
                    '<td><input id="tab" type="text" class="quantity" min="0" value="3"/>&nbsp;</td><span style="color: red;"></span>\n';
                txt = txt + '</tr></table>\n';

                modalWindow.container.append( txt );

                $(".quantity").keypress(function (e) {
                    //if the letter is not digit then display error and don't type anything
                    let errmsg = $(this).next();
                    if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                        //display error message
                        $(errmsg).html("Digits Only").show().fadeOut("slow");
                        return false;
                    }
                });

                modalWindow.foot.append( '<button id="submit_modal1" class="submit" style="float: left;">Обновить</button>\n'+
                    '<button id="button_modal_close2" class="chancel" style="float: right;">Отмена</button>');

                $('#submit_modal1').on('click', function (){
                    let but=$('.button_import_working');
                    but.val('');
                    but.click();
                    modalWindow.showModal(false);
                    return false;
                });

                //кнопка закрытия без сохранения
                $('#button_modal_close2').on('click', function () {
                    modalWindow.showModal(false);
                });

            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });

        });

        $(".button_import_working").on('change',function(){
            let div = $('#div').val();
            let pos = $('#pos').val();
            let fio = $('#fio').val();
            let tab = $('#tab').val();
            let send_file = $('#url_send_file_div').val();
            let input = $('.button_import_working');
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'inf_import',
                'column_div': div,
                'column_pos': pos,
                'column_fio': fio,
                'column_tabel': tab});
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_imp'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            })

        });
    }

    importTab() {
        // $('#test').text('12345');
        $('.link_import_tab').on('click', function() {
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Табельный номер:</td><td><input id="inf_tab" type="text" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>ФИО:</td><td><input id="inf_fio" type="text" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            // $('#test').text('link');

            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let button = $('.button_import_tab');
                button.val('');
                button.click();
                modalWindow.showModal(false);
                // $('#test').text('sending');
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
        });

        $(".button_import_tab").on('change',function() {
            let send_file = $('#url_send_file_tab').val();
            let inf_tab = $('#inf_tab').val();
            let inf_fio = $('#inf_fio').val();
            let input = $('.button_import_tab');
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'inf_import',
                'inf_tab': inf_tab,
                'inf_fio': inf_fio});
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function () {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_imp'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        })
                    }, 5000);
                }
            })
        })


    };

    exportCardSIZ(){
        $('.export_card_siz').on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Экспорт данных');
            let txt = '<p>После нажатия кнопки "Экспорт" начнется формирование карточек СИЗ </p>\n';
            txt = txt + '<p>по окончании формирования, их можно будет скачать в течении месяца</p>\n'+
                '<p>на страничке "Файлы" главного меню.</p>\n';
            modalWindow.container.append( txt );
            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Экспорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');
            modalWindow.showModal(true);

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                modalWindow.showModal(false);
            });

            $('#submit_modal').on('click', function () {
                let goto = $('#url_export_word').val();
                let exp_info = 'exportCardSIZ';
                modalWindow.showModal(false);
                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : exp_info}),
                    contentType: "application/json; charset=utf-8",
                    success: function(data) {

                    }
                });
            });
        })
    };

    exportPresenceSIZ(){
        $('.export_presence_siz').on('click', function () {
            let goto = $('#url_export_excel').val();
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения экспорта обеспеченности');
            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'exp_info' : 'exportPresenceSIZ'}),
                contentType: "application/json; charset=utf-8",
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress_excel = $('#url_progress_excel').val();

                        $.ajax({
                            url: url_progress_excel,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_neural'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                // $('#test').text(progress_index);
                                modalWindow.title.text('Дождитесь завершения распознования СИЗ!   ' + progress_index + '%');
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });
        })
    };

    exportOrderSIZ(){
        $('.export_order_siz').on('click', function(){
            // $('.button_add_learn_neural').data('act', $(this).data('act'));
            modalWindow.clearModal();
            modalWindow.title.text('Укажите дату по которую необходимо сформировать заявку');
            let txt = '<table>\n';
            txt = txt + '<tr><td>Формируем заявку по:</td><td><input id="column_date_end" type="date"' +
                '/>&nbsp;</td><span style="color: red;"></span></tr>\n';
            txt = txt + '</table>\n';
            modalWindow.container.append( txt );
            let date = new Date();
            let currentDate = date.toISOString().slice(0,10);
            $('#column_date_end').val(currentDate);

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Расчет</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let goto = $('#url_export_excel').val();
                let date_end = $('#column_date_end').val();
                modalWindow.clearModal();
                $('#modal_title').text('Дождитесь завершения формирования заявки');
                let txt = '<div class="progressbar">\n'+
                        '<span class="set_bar" style="width: 0"></span>\n'+
                        "</div>";
                modalWindow.container.append( txt );
                modalWindow.showModal(true);

                $.ajax({
                    url: goto,
                    type: "POST",
                    data: JSON.stringify({'exp_info' : 'exportOrderSIZ',
                            'date_end' : date_end}),
                    contentType: "application/json; charset=utf-8",
                    success: function() {
                        let IntervalLoad = setInterval(function myInterval() {
                            let url_progress = $('#url_progress_excel').val();
                            $.ajax({
                                url: url_progress,
                                type: "POST",
                                data: JSON.stringify({'message': 'get_progress_excel_exp'}),
                                contentType: "application/json; charset=utf-8",
                                success: function (data) {
                                    let progress_index = data['progress'];
                                    modalWindow.title.text('Дождитесь завершения формирования заявки!   ' + progress_index + '%' + data['action']);
                                    $('.set_bar').css('width', progress_index + '%');
                                    if (data['action'] === 'stop' || progress_index > 95) {
                                        modalWindow.showModal(false);
                                        clearInterval(IntervalLoad);
                                    }
                                }
                            });
                        }, 5000);
                    }
                });
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
        });
    };

    recognizeSIZ() {
        $('.recognize_siz').on('click', function () {
            let goto = $('#url_working_of_neural').val();
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения распознования СИЗ!');
            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'action' : 'recognize'}),
                contentType: "application/json; charset=utf-8",
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress_neural = $('#url_progress_neural').val();

                        $.ajax({
                            url: url_progress_neural,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_neural'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения распознования СИЗ!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });
        })
    }

    trainingNeural() {
        $('.training_neural').on('click', function () {
            let goto = $('#url_working_of_neural').val();
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения обучения!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            $.ajax({
                url: goto,
                type: "POST",
                data: JSON.stringify({'action' : 'training'}),
                contentType: "application/json; charset=utf-8",
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress_neural').val();

                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_neural'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения обучения!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });

        });
    }

    inputLearnNetwork(){
        $('.link_add_learn_neural').on('click', function(){
            $('.button_add_learn_neural').data('act', $(this).data('act'));
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table>\n';
            txt = txt + '<tr><td>Входное наименование СИЗ:</td><td><input id="column_learn_input_name" type="text" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span></tr>\n';
            txt = txt + '<tr><td>Выходное наименование:</td><td><input id="column_learn_out_name" type="text" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span></tr>\n';
            txt = txt + '<tr><td>ОТТ СИЗ:</td><td><input id="column_learn_OTT" type="text" class="quantity" ' +
                'min="0" value="2"/>&nbsp;</td><span style="color: red;"></span></tr>\n';
            txt = txt + '</table>\n';
            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but=$('.button_add_learn_neural');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
        });

        //Отправляем данные в таблицу для редакции
        $(".button_add_learn_neural").on('change',function(){
            let send_file = $('#url_import_learn_neural').val();
            let act = $(this).data('act');
            let input = $('.button_add_learn_neural');
            let column_learn_input_name = $('#column_learn_input_name').val();
            let column_learn_out_name = $('#column_learn_out_name').val();
            let column_learn_OTT = $('#column_learn_OTT').val();
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'import_learn_neural',
                'column_learn_input_name': column_learn_input_name,
                'column_learn_out_name': column_learn_out_name,
                'column_learn_OTT': column_learn_OTT,
                'act': act});
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_work'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });

        });

    };

    inputKeyWord() {
        $('.link_key_world').on('click', function () {
            $('.button_key_world').data('act', $(this).data('act'));
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Ключевые слова:</td><td><input id="column_key_word" type="text" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr></table>\n';
            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but=$('.button_key_world');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });

        });
        //Отправляем данные в таблицу для редакции
        $(".button_key_world").on('change',function(){
            let send_file = $('#url_input_key_word').val();
            let act = $(this).data('act');
            let input = $('.button_key_world');
            let column_key_word = $('#column_key_word').val();
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'import_key_word',
                'column_key_word': column_key_word, 'act': act});
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success:function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress').val();
                        slaveNeuralInputKeyWord.getDataTable();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_work'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });

        });

    }

    importIkar() {
        $('.link_import_ikar').on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 0, второй 1 и т.д.</p>\n';
            txt = txt + '<table><tr>\n';
            txt = txt + '<td>Табельный номер:</td><td><input id="ik_tab" type="text" class="quantity" ' +
                'min="0" value="0"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Дата выдачи СИЗ:</td><td><input id="ik_date" type="text" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Количество выданых СИЗ:</td><td><input id="ik_quantity" type="text" class="quantity" ' +
                'min="0" value="2"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Наименование СИЗ:</td><td><input id="ik_name" type="text" class="quantity" ' +
                'min="0" value="3"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr></table>\n';

            modalWindow.container.append( txt );

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but = $('.button_import_ikar');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
            //Отправляем данные в таблицу для редакции
        });
        $(".button_import_ikar").on('change',function(){
            let send_file = $('#url_import_ikar').val();
            let input = $('.button_import_ikar');
            let ik_tab = $('#ik_tab').val();
            let ik_date = $('#ik_date').val();
            let ik_count = $('#ik_quantity').val();
            let ik_name = $('#ik_name').val();
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'ik_import',
                'ik_tab': ik_tab,
                'ik_date': ik_date,
                'ik_count': ik_count,
                'ik_name': ik_name});
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения импорта!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress_excel').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_excel_imp'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения импорта!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });

        });

    }

    exportYearSIZ() {
        $('.export_year_siz').on('click', function () {
            modalWindow.clearModal();
            modalWindow.title.text('Укажите номера столбцов с необходимой информацией в файле excel цифрами');
            let txt = '<p>Первый столбец это 1, второй 2 и т.д.</p>\n';
            txt = txt + '<p>ВНИМАНИЕ!!! Если необходимо выполнить планирование с 100% обеспеченностью,</p>\n';
            txt = txt + '<p>то в "Выдача недостающих СИЗ в течении (месяцев)" указываем в течении скольки</p>\n';
            txt = txt + '<p>месяцев мы обеспечим 100% выдачу недостающих СИЗ, иначе указываем 0</p>\n';
            txt = txt + '<table><tr>\n';

            txt = txt + '<td>Выдача недостающих СИЗ в течении (месяцев):</td><td><input id="full_provision" type="text" class="quantity" ' +
                'min="0" value="1"/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr>\n';

            txt = txt + '<tr>\n';
            txt = txt + '<td>Планируем на год:</td><td><input id="year" type="text" class="quantity" ' +
                'min="0" value=""/>&nbsp;</td><span style="color: red;"></span>\n';
            txt = txt + '</tr></table>\n';

            modalWindow.container.append( txt );
            $('#year').val(new Date().getFullYear()+1);

            $(".quantity").keypress(function (e) {
                //if the letter is not digit then display error and don't type anything
                let errmsg = $(this).next();
                if (e.which !== 8 && e.which !== 0 && (e.which < 48 || e.which > 57)) {
                    //display error message
                    $(errmsg).html("Digits Only").show().fadeOut("slow");
                    return false;
                }
            });

            modalWindow.foot.append( '<button id="submit_modal" class="submit" style="float: left;">Импорт</button>\n'+
                '<button id="button_modal_close" class="chancel" style="float: right;">Отмена</button>');

            modalWindow.showModal(true);

            $('#submit_modal').on('click', function (){
                let but = $('.button_year_siz');
                but.val('');
                but.click();
                modalWindow.showModal(false);
                return false;
            });

            //кнопка закрытия без сохранения
            $('#button_modal_close').on('click', function () {
                // stop_interval();
                modalWindow.showModal(false);
            });
            //Отправляем данные в таблицу для редакции
        });
        $(".button_year_siz").on('change',function(){
            let send_file = $('#url_year_siz').val();
            let input = $('.button_year_siz');
            // let size_siz = $('#size_siz').val();
            // let year_rab = $('#year_rab').val();
            let full_provision = $('#full_provision').val();
            let year = $('#year').val();
            // let one_quarter_rab = $('#one_quarter_rab').val();
            let myFormData = new FormData();
            let column = JSON.stringify({'set_column' : 'ik_import',
                'full_provision': full_provision,
                'year': year});
            modalWindow.clearModal();
            $('#modal_title').text('Дождитесь завершения формированя заявки!');

            let txt = '<div class="progressbar">\n'+
                    '<span class="set_bar" style="width: 0"></span>\n'+
                    "</div>";
            modalWindow.container.append( txt );
            modalWindow.showModal(true);
            myFormData.append('file', input.prop('files')[0]);
            myFormData.append('column', column);
            $.ajax({
                url: send_file,
                type: 'POST',
                cache: false,
                // отключаем обработку передаваемых данных, пусть передаются как есть
                processData: false,
                // отключаем установку заголовка типа запроса. Так jQuery скажет серверу что это строковой запрос
                contentType: false,
                data: myFormData,
                success: function() {
                    let IntervalLoad = setInterval(function myInterval() {
                        let url_progress = $('#url_progress_excel').val();
                        $.ajax({
                            url: url_progress,
                            type: "POST",
                            data: JSON.stringify({'message': 'get_progress_year_siz'}),
                            contentType: "application/json; charset=utf-8",
                            success: function (data) {
                                let progress_index = data['progress'];
                                modalWindow.title.text('Дождитесь завершения формирования заявки!   ' + progress_index + '%' + data['action']);
                                $('.set_bar').css('width', progress_index + '%');
                                if (data['action'] === 'stop') {
                                    modalWindow.showModal(false);
                                    clearInterval(IntervalLoad);
                                }
                            }
                        });
                    }, 5000);
                }
            });

        });

    }

}