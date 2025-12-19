class CreateTable {
    constructor(typeTable, stanceTable, nameTableInBase, editDelButton, inPage, page, onClicked, columnClick) {
        this.typeTable = typeTable;
        this.stanceTable = stanceTable;
        this.nameTableInBase = nameTableInBase;
        this.editDelButton = editDelButton;
        this.inPage = inPage;
        this.page = page;
        this.onClicked = onClicked;
        this.columnClick = columnClick;
        this.colspan = 0;
        this.urlDropMasterChange = $('#url_drop_master_change').val();
        this.urlGetInfoHead = $('#url_get_info_head').val();
        this.urlGetInfo = $('#url_get_info').val();
        this.urlNewRecord = $('#url_new_record').val();
        this.urlGetInfoToAdd = $('#url_get_info_to_add').val();
        this.urlGetData = $('#url_get_data_list').val();
        this.urlGetHeadName = $('#url_get_head_name').val();
        this.urlGetRecordToEdit = $('#url_get_record_to_edit').val();
        this.urlEditRecord = $('#url_edit_record').val();
        this.urlDeleteRecord = $('#url_delete_record').val();
        this.urlInfoDeleteRecord = $('#url_info_delete_record').val();
        this.urlDownloads = $('#url_downloads').val();
        this.idMaster = NaN;
        this.head = '';
        this.caption = '';
        this.body = '';
        this.foot = '';


    };

    showTable() {
        this.head = $('.' + this.stanceTable).children().children().children().first().next();
        this.caption = $(this.head).prev();
        this.body = $(this.head).next();
        this.foot = $(this.body).next().children().children().children();
        this.body.data('in_page', this.inPage);
        this.body.data('page', this.page);
        if (this.typeTable === 'master') {
            this.getHeadName();
            this.getDataTable();
            this.generateAddButton();
        }
        if (this.typeTable === 'slave') {
            if (this.stanceTable !== 'info') {
                this.getHeadName();
                this.generateAddButton();
            } else {

            }
        }

    };

    generateAddButton() {
        let objectAdd = this;
        $('#addButton'+this.nameTableInBase).on('click', function(){
            modalWindow.generateModalForAdd(objectAdd);
        });
    };

    generateEditButton() {
        let objectEdit = this;
        let objects = $('.edit_object'+this.nameTableInBase);
        $(objects).unbind("click");
        $(objects).on('click', function(){
            let idEdit = $(this).parent().parent().data('id');
            modalWindow.generateModalForEdit(objectEdit, idEdit);
        });

    };

    generateDeleteButton() {
        let objectDelete = this;
        let objects = $('.delete_object'+this.nameTableInBase);
        $(objects).unbind("click");
        $(objects).on('click', function(){
            let row = this;
            modalWindow.generateModalForDelete(objectDelete, row);
        });

    };

    setColspan(order) {
        let span = 1;
        $.each(order, function(){
            ++span;
        });
        this.colspan = span;
        $(this.foot).parent().first().attr('colspan', this.colspan);
    }

    generateOnClickColumnItem() {
        let nameTableInBase = this.nameTableInBase;
        alignOnClickColumnRow(nameTableInBase);
    }

    downloads() {
        let goto = this.urlDownloads;
        let nameTableInBase = this.nameTableInBase;
        let id_file = this.idMaster;
        $.ajax({
            type: 'POST',
            url:  goto,
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'id_file': id_file}),
            contentType: "application/json; charset=utf-8",
            cache: false,
            processData: false,
            xhrFields: {
            responseType: 'blob'
            },
            success: function (data) {
                let a = document.createElement('a');
                let url = window.URL.createObjectURL(data);
                a.href = url;
                a.download = data['filename'];
                document.body.append(a);
                a.click();
                a.remove();
                window.URL.revokeObjectURL(url);
            }
        });
    }

    getHeadName() {
        $(this.caption).children().first().attr('id', 'addButton' + this.nameTableInBase);
        let goto = this.urlGetHeadName;
        let nameTableInBase = this.nameTableInBase;
        let idMaster = this.idMaster;
        let head = this.head;
        let editDelButton = this.editDelButton;
        let txt = '';
        let mainObject = this;
        $.ajax({
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'idMaster': idMaster}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                $(head).children().remove();
                let i = 0;
                txt = txt + '<tr>\n';
                txt = txt + '<th>#</th>\n';
                $.each(data['list_tab_name'], function() {
                    let order = data['order'];
                    mainObject.setColspan(order);
                    let objects = _.pick(data['list_tab_name'][i], order);
                    $.each(objects, function(keys, values) {
                        if (keys !== 'id') {
                            txt = txt + '<th data-col="' + keys + '">' + values + '</th>\n';
                        }
                    });
                    ++i;
                });
                if (editDelButton === 'editDel' || editDelButton === 'edit' || editDelButton === 'del'){
                    txt = txt + '<th>Правка</th>\n';
                }
                txt = txt + '</tr>\n';
                $(head).append( txt );
            }
        });

    };

    getDataTable() {
        if (this.typeTable === 'master') {
            this.dataGetMaster();
            this.buildButtonNavigation();
        }
        if (this.typeTable === 'slave') {
            this.dataGetSlave();
            this.buildButtonNavigation();
        }
    };

    getAdditionalInfoHead() {
        let goto = this.urlGetInfoHead;
        let nameTableInBase = this.nameTableInBase;
        let currentTable = this;
        let i = 0;
        let id = 1;
        $.ajax({
            async: false,
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                currentTable.generateTableInfo();
                $.each(data['list_tab_name'], function () {
                    let order = data['order'];
                    let objects = _.pick(data['list_tab_name'][i], order);
                    $.each(objects, function (keys, values) {
                        if (keys !== 'id') {
                            $('#headInfo' + id).text(values);
                        }
                        ++i;
                        ++id;
                    });

                });
            }
        });
    };

    generateTableInfo() {
        let bodyInfo = $('#bodyInfo');
        bodyInfo.children().remove();
        let txt = '';
        for (let i = 1; i < 7; i++) {
          txt = txt + '<tr><td style="color: #001338" id="headInfo'+i+
              '"></td><td style="color: blue; font-weight: bold" id="dataInfo'+i+'"></td>\n';

          txt = txt + '<td style="color: #001338" id="headInfo'+parseInt(i+6)+
              '"></td><td style="color: blue; font-weight: bold" id="dataInfo'+parseInt(i+6)+'"></td>\n';

          txt = txt + '<td style="color: #001338" id="headInfo'+parseInt(i+12)+
              '"></td><td style="color: blue; font-weight: bold" id="dataInfo'+parseInt(i+12)+'"></td></tr>\n';
        }
        bodyInfo.append(txt);
    };

    getAdditionalInfo() {
        let goto = this.urlGetInfo;
        let nameTableInBase = this.nameTableInBase;
        let idMaster = this.idMaster;
        let i = 0;
        let id = 1;
        $.ajax({
            async: false,
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'idMaster': idMaster}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                $('#titleInfoText').text(data['titleInfoText']);
                $.each(data['list_tab_name'], function () {
                    let order = data['order'];
                    let objects = _.pick(data['list_tab_name'][i], order);
                    $.each(objects, function (keys, values) {
                        if (keys !== 'id') {
                            $('#dataInfo' + id).text(values);
                        }
                        ++i;
                        ++id;
                    });

                });
            }
        });
    };

    dataGetSlave() {
        let goto = this.urlGetData;
        let columnClick = this.columnClick;
        let nameTableInBase = this.nameTableInBase;
        let inPage = this.body.data('in_page');
        let page = this.body.data('page');
        let body = this.body;
        let onClicked = this.onClicked;
        let editDelButton = this.editDelButton;
        let idMaster = this.idMaster;
        $.ajax({
            async: false,
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'in_page': inPage,
                                        'page': page, 'idMaster': idMaster}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                $(body).children().remove();
                if (data['show'] === 'true') {
                    let np = page * inPage;
                    let i = 0;
                    let order = data['order'];
                    $(body).data('counttable', data['count']);
                    $.each(data['data'], function () {
                        let txt = '';
                        let objects = _.pick(data['data'][i], order);
                        $.each(objects, function (keys, values) {
                            if (keys === 'id') {
                                ++np;
                                txt = txt + '<tr data-id=' + values + ' data-table=' + data['table'] + '>\n';
                                txt = txt + '<td>' + np + '</td>\n';

                            }
                            if (keys !== 'id') {
                                if (onClicked === 'yes' && columnClick === keys) {
                                    txt = txt + '<td class="changeSlave' + nameTableInBase + '" data-edit="' + keys + '"';
                                    txt = txt + 'style="text-decoration: underline; cursor: pointer;">' + values + '</td>\n';
                                } else {
                                    txt = txt + '<td data-edit="' + keys + '">' + values + '</td>\n';
                                }
                            }
                        });
                        if (editDelButton === 'editDel') {
                            txt = txt + '<td>\n';
                            txt = txt + '<a class="edit_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                            txt = txt + '<span class="material-icons button edit">edit</span>\n';
                            txt = txt + '</a>\n';
                            txt = txt + '<a class="delete_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                            txt = txt + '<span class="material-icons button delete">delete</span>\n';
                            txt = txt + '</a>\n';
                            txt = txt + '</td>\n';
                        }
                        if (editDelButton === 'del') {
                            txt = txt + '<td>\n';
                            txt = txt + '<a class="delete_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                            txt = txt + '<span class="material-icons button delete">delete</span>\n';
                            txt = txt + '</a>\n';
                            txt = txt + '</td>\n';
                        }
                        if (editDelButton === 'edit') {
                            txt = txt + '<td>\n';
                            txt = txt + '<a class="edit_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                            txt = txt + '<span class="material-icons button edit">edit</span>\n';
                            txt = txt + '</a>\n';
                            txt = txt + '</td>\n';
                        }
                        txt = txt + '</tr>\n';
                        $(body).append(txt);
                        ++i;
                    });

                } else {
                    body.inPage = 0;
                    body.page = 0;
                    $(body).data('counttable', 0);
                }
            }
        });

        this.generateEditButton();
        this.generateDeleteButton();
        if (onClicked === 'yes') {
            this.generateOnClickColumnItem()
        }
    };

    dataGetMaster() {
        let goto = this.urlGetData;
        let columnClick = this.columnClick;
        let nameTableInBase = this.nameTableInBase;
        let inPage = this.body.data('in_page');
        let page = this.body.data('page');
        let body = this.body;
        let onClicked = this.onClicked;
        let editDelButton = this.editDelButton;
        $.ajax({
            async: false,
            url: goto,
            type: "POST",
            data: JSON.stringify({'nameTableInBase' : nameTableInBase, 'in_page': inPage, 'page': page}),
            contentType: "application/json; charset=utf-8",
            success: function(data) {
                $(body).children().remove();
                let np = page * inPage;
                let i = 0;
                let order = data['order'];
                $(body).data('counttable', data['count']);
                $.each(data['data'], function () {
                    let txt = '';
                    let objects = _.pick(data['data'][i], order);
                    $.each(objects, function (keys, values) {
                        if (keys === 'id') {
                            ++np;
                            txt = txt + '<tr data-id=' + values + ' data-table=' + data['table'] + '>\n';
                            txt = txt + '<td>' + np + '</td>\n';

                        }
                        if (keys !== 'id') {
                            if (onClicked === 'yes' && columnClick === keys) {
                                txt = txt + '<td class="changeSlave' + nameTableInBase + '" data-edit="' + keys + '"';
                                txt = txt + 'style="text-decoration: underline; cursor: pointer;">' + values + '</td>\n';
                            } else {
                                txt = txt + '<td data-edit="' + keys + '">' + values + '</td>\n';
                            }
                        }
                    });
                    if (editDelButton === 'editDel') {
                        txt = txt + '<td>\n';
                        txt = txt + '<a class="edit_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                        txt = txt + '<span class="material-icons button edit">edit</span>\n';
                        txt = txt + '</a>\n';
                        txt = txt + '<a class="delete_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                        txt = txt + '<span class="material-icons button delete">delete</span>\n';
                        txt = txt + '</a>\n';
                        txt = txt + '</td>\n';
                    }
                    if (editDelButton === 'del') {
                        txt = txt + '<td>\n';
                        txt = txt + '<a class="delete_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                        txt = txt + '<span class="material-icons button delete">delete</span>\n';
                        txt = txt + '</a>\n';
                        txt = txt + '</td>\n';
                    }
                    if (editDelButton === 'edit') {
                        txt = txt + '<td>\n';
                        txt = txt + '<a class="edit_object' + nameTableInBase + '" style="text-decoration: none;">\n';
                        txt = txt + '<span class="material-icons button edit">edit</span>\n';
                        txt = txt + '</a>\n';
                        txt = txt + '</td>\n';
                    }
                    txt = txt + '</tr>\n';
                    $(body).append(txt);
                    ++i;
                });
            }
        });

        this.generateEditButton();
        this.generateDeleteButton();
        if (onClicked === 'yes') {
            this.generateOnClickColumnItem()
        }
    };

    buildButtonNavigation(){
        let currentTable = this;
        let body = this.body;
        let counttable = parseInt(body.data('counttable'));
        let inPage = parseInt(body.data('in_page'));
        let page = parseInt(body.data('page'));
        this.foot.children().remove();
        let sheet = Math.ceil(counttable/inPage);
        sheet=sheet-1;
        let txt = "";

        if (sheet<8){
            txt = currentTable.AddPrevButton(txt);

            for (let i = 0; i <= sheet; i++){
                if (!(i === page)){
                    txt = currentTable.AddOtherButton(txt, i);
                }
                else {
                    txt = currentTable.AddCurrentButton(txt, page);
                }
            }
            txt = currentTable.AddNextButton(txt);
            this.foot.append(txt);
        }

        if (8<=sheet){
            txt = currentTable.AddPrevButton(txt);

            for (let i = 0; i <= sheet; i++){
                if (i === page && i<3){
                    if (i === 0){
                        txt = currentTable.AddCurrentButton(txt, page);
                        txt = currentTable.AddOtherButton(txt, i+1);
                        txt = currentTable.AddOtherButton(txt, i+2);
                    }
                    if (i === 1){
                        txt = currentTable.AddOtherButton(txt, i-1);
                        txt = currentTable.AddCurrentButton(txt, page);
                        txt = currentTable.AddOtherButton(txt, i+1);
                    }
                    if (i === 2){
                        txt = currentTable.AddOtherButton(txt, i-2);
                        txt = currentTable.AddOtherButton(txt, i-1);
                        txt = currentTable.AddCurrentButton(txt, page);
                        txt = currentTable.AddOtherButton(txt, i+1);
                    }

                    txt = currentTable.AddSkipButton(txt);
                    txt = currentTable.AddOtherButton(txt, sheet);
                }

                if (i === page && i>2 && i<sheet-2){
                    txt = currentTable.AddOtherButton(txt, 0);
                    txt = currentTable.AddSkipButton(txt);
                    txt = currentTable.AddOtherButton(txt, i-1);
                    txt = currentTable.AddCurrentButton(txt, page);
                    txt = currentTable.AddOtherButton(txt, i+1);
                    txt = currentTable.AddSkipButton(txt);
                    txt = currentTable.AddOtherButton(txt, sheet);

                }

                if (i === page && i>sheet-3){
                    txt = currentTable.AddOtherButton(txt, 0);
                    txt = currentTable.AddSkipButton(txt);

                    if (i === sheet-2){
                        txt = currentTable.AddOtherButton(txt, i-1);
                        txt = currentTable.AddCurrentButton(txt, page);
                        txt = currentTable.AddOtherButton(txt, i+1);
                        txt = currentTable.AddOtherButton(txt, i+2);
                    }

                    if (i === sheet-1){
                        txt = currentTable.AddOtherButton(txt, i-1);
                        txt = currentTable.AddCurrentButton(txt, page);
                        txt = currentTable.AddOtherButton(txt, i+1);
                    }

                    if (i === sheet){
                        txt = currentTable.AddOtherButton(txt, i-2);
                        txt = currentTable.AddOtherButton(txt, i-1);
                        txt = currentTable.AddCurrentButton(txt, page);
                    }

                }

            }
        txt = currentTable.AddNextButton(txt);
        this.foot.append(txt);

        }

        //привязываем функции к кнопкам навигации
        $(this.foot.children()).each(function(){
            if ($(this).children().data('init') === 'num'){
                    $($(this).children()).on('click', function () {
                        let newPage = parseInt($(this).text());
                        if (!(page === newPage)){
                            // let self = $(this).parent().parent().parent().parent().parent().prev();
                            currentTable.body.data('page', newPage);
                            currentTable.getDataTable();
                            currentTable.buildButtonNavigation();
                        }
                    });
            }

            if ($(this).children().data('init') === 'prev'){
                    $($(this).children()).on('click', function () {
                        if (0<page){
                            let newPage = page - 1;
                            // let self = $(this).parent().parent().parent().parent().parent().prev();
                            currentTable.body.data('page', newPage);
                            currentTable.getDataTable();
                            currentTable.buildButtonNavigation();
                        }
                    });
            }

            if ($(this).children().data('init') === 'next'){
                    $($(this).children()).on('click', function () {
                        if (page<(sheet)){
                            let newPage = page + 1;
                            // let self = $(this).parent().parent().parent().parent().parent().prev();
                            currentTable.body.data('page', newPage);
                            currentTable.getDataTable();
                            currentTable.buildButtonNavigation();
                        }
                    });
            }
        });
    };

    AddPrevButton(txt){
        // txt = txt + "<li>\n";
        // txt = txt + "<a data-init='prev' style='background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699),"+
        //     " color-stop(1, #004a99)); cursor: pointer'>Previous</a></li>\n";
        return txt
    };

    AddNextButton(txt){
        // txt = txt + "<li>\n";
        // txt = txt + "<a data-init='next' style='background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699),"+
        //     " color-stop(1, #004a99)); cursor: pointer'>Next</a></li>\n";
        return txt
    };

    AddSkipButton(txt){
        txt = txt + "<li>\n";
        txt = txt + "   <a data-init='...' style='text-decoration: none; "+
            "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #406699), color-stop(1, #404a99))'>...</a>\n";
        txt = txt + "</li>\n";
        return txt
    };

    AddCurrentButton(txt, num){
        txt = txt + "<li>\n";
        txt = txt + "   <a data-init='num' style='text-decoration: none; "+
            "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #990018), color-stop(1, #7f0017))'>"+
            num +"</a>\n";
        txt = txt + "</li>\n";
        return txt
    };

    AddOtherButton(txt, num){
        txt = txt + "<li>\n";
        txt = txt + "   <a data-init='num' style='text-decoration: none; cursor: pointer;"+
            "background:-webkit-gradient( linear, left top, left bottom, color-stop(0.05, #006699), color-stop(1, #004a99))'>"+
            num +"</a>\n";
        txt = txt + "</li>\n";
        return txt
    };

}
